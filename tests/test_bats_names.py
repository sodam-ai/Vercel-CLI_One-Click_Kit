"""Run the four real bat files in a sandbox copy whose folder name has Korean, spaces, () and [].
Fake npm/vercel come first on PATH and no real browser is opened."""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
import uuid

from harness import FAKE_VC, NODE_DIR, QA, WT

PASS: list[str] = []
FAIL: list[str] = []


def check(name: str, cond: object, info: object = "") -> None:
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {info}"))


root = QA / "sandbox" / ("b" + uuid.uuid4().hex[:7])
kit = root / os.environ.get("KIT_NAME", "키트 (1) [v2]")
shutil.copytree(WT / "lib", kit / "lib")
bats = {"시작하기.bat": "home", "INSTALL.bat": "install", "RUN.bat": "manage", "UNINSTALL.bat": "remove"}
for name in bats:
    shutil.copy(WT / name, kit / name)

fake = root / "fakebin"
(fake / "node_modules/vercel/dist").mkdir(parents=True)
(fake / "node_modules/vercel/dist/vc.js").write_text(FAKE_VC, encoding="utf-8")
(fake / "vercel.cmd").write_text('@node "%~dp0node_modules\\vercel\\dist\\vc.js" %*\r\n', encoding="ascii")
log = root / "npm_calls.txt"
(fake / "npm.cmd").write_text(
    f'@echo off\r\nif "%~1"=="-v" (echo 10.0.0& exit /b 0)\r\nif "%~1"=="config" exit /b 0\r\n>>"{log}" echo %*\r\n',
    encoding="ascii")

sysroot = os.environ.get("SystemRoot", r"C:\Windows")
env = dict(os.environ)
env.pop("Path", None)
env["PATH"] = os.pathsep.join([str(fake), str(NODE_DIR), sysroot + r"\System32",
                               sysroot + r"\System32\WindowsPowerShell\v1.0"])
env["FAKE_LOG"] = str(root / "calls.jsonl")
for key in ("APPDATA", "LOCALAPPDATA", "USERPROFILE", "TEMP", "TMP"):
    (root / key).mkdir()
    env[key] = str(root / key)

server = kit / "lib/dash_server.ps1"
original = server.read_text(encoding="utf-8-sig")
HOOK = ("function Get-FreshPath { return $env:Path }\n"
        "function Open-Browser($exe, $args_) { return $null }\n"
        "function Open-Target($file, $argList) { }\n")


def set_browser(found: bool) -> None:
    fn = "function Find-Browser { return 'NONE' }\n" if found else "function Find-Browser { return $null }\n"
    server.write_text(original.replace("#@@TESTHOOK@@", HOOK + fn), encoding="utf-8-sig")


start = kit / "lib/start.ps1"
src = start.read_text(encoding="utf-8-sig")
a = src.index("function Refresh-Path {")
b = src.index("function ", a + 10)
src = src[:a] + "function Refresh-Path { }\n\n# test\n" + src[b:]
src = src.replace("$k = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')", "throw 'no-key'")
src = src.replace("[void]$Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')", "")
start.write_text(src, encoding="utf-8-sig")


def work_dirs() -> list:
    return sorted((root / "TEMP").glob("vercel-kit-*"))


def run_bat(name: str, arg: str = "", answers: str = "0\r\n\r\n\r\n") -> tuple:
    command = f'cmd /c ""{kit / name}" {arg}"'
    try:
        r = subprocess.run(command, input=answers.encode("cp949"), capture_output=True, env=env, timeout=90)
    except subprocess.TimeoutExpired as exc:
        return "timeout", (exc.stdout or b"").decode("cp949", "replace")
    out = r.stdout + r.stderr
    return r.returncode, out.decode("utf-8", "replace") + out.decode("cp949", "replace")


# 1) double click -> dashboard window, correct first tab
set_browser(True)
for name, tab in bats.items():
    before = set(work_dirs())
    rc, out = run_bat(name)
    new = [d for d in work_dirs() if d not in before]
    check(f"{name}: black window closes by itself (dashboard started)", rc == 0 and len(new) == 1, (rc, out[-400:]))
    if len(new) != 1:
        continue
    port, token = (new[0] / "ready").read_text(encoding="utf-8-sig").split()
    page = urllib.request.urlopen(f"http://127.0.0.1:{port}/?k={token}", timeout=10).read().decode("utf-8")
    check(f"{name}: opens the '{tab}' screen", f"var START_TAB = '{tab}';" in page)
    req = urllib.request.Request(f"http://127.0.0.1:{port}/api/quit", data=b"{}", method="POST",
                                 headers={"X-Kit-Token": token})
    urllib.request.urlopen(req, timeout=10).read()
    for _ in range(50):
        if not new[0].exists():
            break
        time.sleep(0.2)
    check(f"{name}: server stops and removes its temp folder", not new[0].exists())

# 2) --classic -> the old black-window menu, no server
MARKS = {"시작하기.bat": "[1] 설치하기", "INSTALL.bat": "[1/6]", "RUN.bat": "번호 입력", "UNINSTALL.bat": "[Y/N]"}
for name, mark in MARKS.items():
    before = set(work_dirs())
    rc, out = run_bat(name, "--classic")
    check(f"{name} --classic: old menu runs without a window", rc == 0 and mark in out and set(work_dirs()) == before,
          (rc, out[-600:]))

# 3) window cannot open -> falls back to the old menu by itself
set_browser(False)
for name, mark in MARKS.items():
    rc, out = run_bat(name)
    check(f"{name}: falls back to the old menu when no browser", rc == 0 and mark in out and "검은 창 메뉴로" in out,
          (rc, out[-600:]))

calls = log.read_text(encoding="cp949", errors="replace") if log.exists() else ""
check("no npm install/uninstall happened during these runs", "install" not in calls, calls)
print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
