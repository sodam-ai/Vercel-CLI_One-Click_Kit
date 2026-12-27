"""lib/install_node.ps1 with fake downloads. Nothing is installed: files go to a sandbox folder and
the user PATH is written to a throwaway registry key that this test creates and deletes."""
import hashlib
import os
import subprocess
import sys
import uuid
import winreg
import zipfile
from pathlib import Path

from harness import QA, WT

PASS: list[str] = []
FAIL: list[str] = []
KEY = r"Software\VkitTest-" + uuid.uuid4().hex[:8]
VER = "v24.0.0"
NAME = f"node-{VER}-win-x64"
SYSROOT = os.environ.get("SystemRoot", r"C:\Windows")


def check(name: str, cond: object, info: object = "") -> None:
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {info}"))


def make_case(sums_ok: bool, machine_path: str = "") -> tuple:
    root = QA / "sandbox" / ("n" + uuid.uuid4().hex[:7])
    (root / "lad").mkdir(parents=True)
    (root / "tmp").mkdir()
    fake_zip = root / "fake.zip"
    with zipfile.ZipFile(fake_zip, "w") as z:
        z.writestr(f"{NAME}/node.exe", "not a real program")
        z.writestr(f"{NAME}/node_modules/npm/bin/npm-cli.js", "//")
    digest = hashlib.sha256(fake_zip.read_bytes()).hexdigest() if sums_ok else "0" * 64
    hook = (
        "function Get-Json($url) { return @([pscustomobject]@{version='v25.0.0';lts=$false},"
        f" [pscustomobject]@{{version='{VER}';lts='Test'}}) }}\n"
        f"function Get-Text($url) {{ return '{digest}  {NAME}.zip' }}\n"
        f"function Save-File($url, $path) {{ Copy-Item -LiteralPath '{fake_zip}' -Destination $path }}\n"
        f"function Get-MachinePath {{ return '{machine_path}' }}\n"
    )
    src = (WT / "lib/install_node.ps1").read_text(encoding="utf-8-sig")
    assert src.count("#@@TESTHOOK@@") == 1 and src.count("OpenSubKey('Environment', $true)") == 1
    src = src.replace("#@@TESTHOOK@@", hook).replace("OpenSubKey('Environment', $true)", f"OpenSubKey('{KEY}', $true)")
    src = src.replace("[Environment]::SetEnvironmentVariable('VKIT_REFRESH', '1', 'User')", "")
    src = src.replace("[Environment]::SetEnvironmentVariable('VKIT_REFRESH', $null, 'User')", "")
    assert "SetEnvironmentVariable('Path'" not in src and "setx " not in src.lower(), "would touch the real PATH"
    script = root / "install_node.ps1"
    script.write_text(src, encoding="utf-8-sig")
    env = dict(os.environ)
    env.update(LOCALAPPDATA=str(root / "lad"), TEMP=str(root / "tmp"), TMP=str(root / "tmp"),
               PROCESSOR_ARCHITECTURE="AMD64")
    return root, script, env


def run(script: Path, env: dict) -> tuple:
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
                       capture_output=True, env=env, timeout=90)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("cp949", "replace")


def user_path() -> tuple:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as k:
        return winreg.QueryValueEx(k, "Path")


def set_user_path(value: str) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, KEY) as k:
        winreg.SetValueEx(k, "Path", 0, winreg.REG_EXPAND_SZ, value)


try:
    root, script, env = make_case(sums_ok=True)
    old = str(root / "lad/Programs/node-portable/node-v18.0.0-win-x64")
    set_user_path(rf"%USERPROFILE%\bin;{old};C:\tools")
    rc, out = run(script, env)
    node_dir = root / "lad/Programs/node-portable" / NAME
    value, kind = user_path()
    check("good download is unpacked", rc == 0 and (node_dir / "node.exe").exists(), (rc, out[-500:]))
    check("new Node comes first, old portable one is dropped, %VAR% stays as written",
          value == rf"{node_dir};%USERPROFILE%\bin;C:\tools" and kind == winreg.REG_EXPAND_SZ, (value, kind))
    check("downloaded zip is deleted", not list((root / "tmp").glob("*.zip")))
    rc, out = run(script, env)
    check("running again does not duplicate PATH entries", rc == 0 and user_path()[0] == value, (rc, user_path()))

    root, script, env = make_case(sums_ok=True)
    set_user_path(r"C:\tools")
    half = root / "lad/Programs/node-portable" / NAME
    half.mkdir(parents=True)
    (half / "node.exe").write_text("half")
    rc, out = run(script, env)
    check("a half-unpacked Node is unpacked again",
          rc == 0 and (half / "node_modules/npm/bin/npm-cli.js").exists() and
          sorted(p.name for p in half.parent.iterdir()) == [NAME], (rc, out[-500:]))

    root, script, env = make_case(sums_ok=False)
    set_user_path(r"C:\tools")
    rc, out = run(script, env)
    check("wrong checksum stops the install", rc == 1 and not (root / "lad/Programs").exists(), (rc, out[-500:]))
    check("wrong checksum leaves PATH alone and removes the file",
          user_path()[0] == r"C:\tools" and not list((root / "tmp").glob("*.zip")))

    old_node = QA / "sandbox" / ("o" + uuid.uuid4().hex[:7])
    old_node.mkdir(parents=True)
    # cmd.exe copy stands in for an old system-wide node.exe: `cmd -v` prints no version, so use a .cmd check instead
    root, script, env = make_case(sums_ok=True, machine_path=str(old_node))
    stub = old_node / "node.exe"
    csharp = 'public class P { public static void Main() { System.Console.WriteLine("v18.19.0"); } }'
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    f"Add-Type -TypeDefinition '{csharp}' -OutputType ConsoleApplication -OutputAssembly '{stub}'"],
                   check=True, capture_output=True, timeout=90)
    set_user_path(r"C:\tools")
    rc, out = run(script, env)
    check("old system-wide Node: explains and changes nothing",
          rc == 1 and "nodejs.org" in out and user_path()[0] == r"C:\tools" and not (root / "lad/Programs").exists(),
          (rc, out[-500:]))

    # real nodejs.org lists, stop before the download
    root, script, env = make_case(sums_ok=True)
    src = (WT / "lib/install_node.ps1").read_text(encoding="utf-8-sig")
    src = src.replace("#@@TESTHOOK@@", "function Save-File($url, $path) { Write-Host \"URL $url\"; throw 'stop here' }")
    script.write_text(src, encoding="utf-8-sig")
    rc, out = run(script, env)
    url = next((l[4:].strip() for l in out.splitlines() if l.startswith("URL ")), "")
    check("real version list gives a nodejs.org zip address", rc == 1 and url.startswith("https://nodejs.org/dist/v")
          and url.endswith("-win-x64.zip"), (rc, out[-500:]))
    if url:
        import urllib.request
        head = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30)
        check("that address exists on nodejs.org", head.status == 200, head.status)
finally:
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY)
    except OSError:
        pass

print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
