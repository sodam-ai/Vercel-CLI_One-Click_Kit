"""lib/folder_rules.ps1 with a pretend user profile."""
import os
import subprocess
import sys
import uuid

from harness import QA, WT

root = QA / "sandbox" / ("r" + uuid.uuid4().hex[:7])
home = root / "home"
refused = ["home", "home/Desktop", "home/Documents", "home/Pictures", "home/Videos", "home/Music", "home/.ssh",
           "home/.config/tool", "home/AppData", "home/AppData/Roaming/com.vercel.cli", "home/AppData/Local/Temp/x",
           "home/AppData/LocalLow/y"]
allowed = ["home/Documents/my-site", "home/Pictures/gallery-site", "home/code/.hidden-ok/site", "work/site"]
for rel in refused + allowed:
    (root / rel).mkdir(parents=True, exist_ok=True)
env = dict(os.environ)
env.update(USERPROFILE=str(home), APPDATA=str(home / "AppData/Roaming"), LOCALAPPDATA=str(home / "AppData/Local"))
env.pop("OneDrive", None)
paths = [str(root / r) for r in refused + allowed]
listing = ",".join("'" + p + "'" for p in paths)
script = f". '{WT / 'lib/folder_rules.ps1'}'; foreach ($p in @({listing})) {{ $r = Resolve-Folder $p 'C:\\kit'; Write-Output ('[' + $r.err + ']') }}"
out = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                     capture_output=True, env=env, timeout=60).stdout.decode("cp949", "replace").split()
ok = 0
bad = 0
for rel, result in zip(refused + allowed, out):
    good = (result != "[]") == (rel in refused)
    ok += good
    bad += not good
    print(("PASS " if good else "FAIL ") + ("refuse " if rel in refused else "allow  ") + rel + ("" if good else f"  -> {result}"))
if len(out) != len(paths):
    bad += 1
    print("FAIL output count", out)

# --- the same places reached by another name: junction, short 8.3 name, subst drive
kit = root / "kitdir"
(kit / "lib").mkdir(parents=True)
(root / "work/loop").mkdir()
jumps = {"work/jump-ssh": "home/.ssh", "work/jump-desktop": "home/Desktop", "work/jump-home": "home",
         "work/jump-config": "home/.config", "work/jump-kit": "kitdir", "work/jump-site": "work/site",
         "work/jump-twice": "work/jump-ssh"}
for link, target in jumps.items():
    subprocess.run(["cmd", "/c", "mklink", "/J", str(root / link), str(root / target)], capture_output=True, check=True)
other = [("work/jump-ssh", True), ("work/jump-desktop", True), ("work/jump-home", True), ("work/jump-config/tool", True),
         ("work/jump-kit", True), ("work/jump-twice", True), ("work/jump-site", False), ("work/jump-hidden/tool", True)]
# like Windows' own "Application Data": a junction that may be walked through but not listed
subprocess.run(["cmd", "/c", "mklink", "/J", str(root / "work/jump-hidden"), str(root / "home/.config")], capture_output=True, check=True)
subprocess.run(["icacls", str(root / "work/jump-hidden"), "/deny", "*S-1-1-0:(RD)", "/L"], capture_output=True, check=True)
listing = ",".join("'" + str(root / r) + "'" for r, _ in other)
extra = f""". '{WT / 'lib/folder_rules.ps1'}'
$kit = '{kit}'
foreach ($p in @({listing})) {{ Write-Output ('[' + (Resolve-Folder $p $kit).err + ']') }}
$fso = New-Object -ComObject Scripting.FileSystemObject
$short = $fso.GetFolder('{home / 'Documents'}').ShortPath
if ($short -match '~') {{ Write-Output ('short[' + (Resolve-Folder $short $kit).err + ']') }} else {{ Write-Output 'short-off' }}
$letter = 90..68 | ForEach-Object {{ [char]$_ }} | Where-Object {{ -not (Test-Path ([string]$_ + ':\\')) }} | Select-Object -First 1
subst "$($letter):" '{home}' | Out-Null
try {{ foreach ($s in '.ssh','Desktop') {{ Write-Output ('subst[' + (Resolve-Folder "$($letter):\\$s" $kit).err + ']') }}
      Write-Output ('subst-ok[' + (Resolve-Folder "$($letter):\\code\\.hidden-ok\\site" $kit).err + ']') }} finally {{ subst "$($letter):" /D | Out-Null }}
"""
Path_ = root / "extra.ps1"
Path_.write_text(extra, encoding="utf-8-sig")
got = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(Path_)],
                     capture_output=True, env=env, timeout=90).stdout.decode("cp949", "replace").split()
want = [(name, refuse) for name, refuse in other] + [("short 8.3 name of Documents", True), ("subst drive -> .ssh", True),
                                                     ("subst drive -> Desktop", True), ("subst drive -> ordinary site", False)]
if len(got) != len(want):
    bad += 1
    print("FAIL extra output count", got)
for (name, refuse), result in zip(want, got):
    if result == "short-off":
        print("SKIP " + name)
        continue
    good = (not result.endswith("[]")) == refuse
    ok += good
    bad += not good
    print(("PASS " if good else "FAIL ") + ("refuse " if refuse else "allow  ") + name + ("" if good else f"  -> {result}"))
subprocess.run(["icacls", str(root / "work/jump-hidden"), "/remove:d", "*S-1-1-0", "/L"], capture_output=True)
for link in [*jumps, "work/jump-hidden"]:
    os.rmdir(root / link)

# --- the protected folder itself is the junction (profile or Downloads moved elsewhere)
for rel in ("real-home/.ssh", "real-home/site", "home2", "real-downloads"):
    (root / rel).mkdir(parents=True, exist_ok=True)
for link, target in (("home-link", "real-home"), ("home2/Downloads", "real-downloads")):
    subprocess.run(["cmd", "/c", "mklink", "/J", str(root / link), str(root / target)], capture_output=True, check=True)
for profile, cases in (("home-link", [("real-home", True), ("real-home/.ssh", True), ("real-home/site", False)]),
                       ("home2", [("real-downloads", True)])):
    moved = dict(env, USERPROFILE=str(root / profile), APPDATA=str(root / profile / "AppData/Roaming"), LOCALAPPDATA=str(root / profile / "AppData/Local"))
    listing = ",".join("'" + str(root / r) + "'" for r, _ in cases)
    script = f". '{WT / 'lib/folder_rules.ps1'}'; foreach ($p in @({listing})) {{ Write-Output ('[' + (Resolve-Folder $p 'C:\\kit').err + ']') }}"
    got = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                         capture_output=True, env=moved, timeout=60).stdout.decode("cp949", "replace").split()
    for (rel, refuse), result in zip(cases, got):
        good = (result != "[]") == refuse
        ok += good
        bad += not good
        print(("PASS " if good else "FAIL ") + ("refuse " if refuse else "allow  ") + f"{rel} (profile is {profile})" + ("" if good else f"  -> {result}"))
    bad += len(got) != len(cases)
os.rmdir(root / "home-link")
os.rmdir(root / "home2/Downloads")

# --- which files are called secret
def secrets(label, files, want):
    global ok, bad
    d = root / "sec" / uuid.uuid4().hex[:6]
    for name, text in files.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            (d / name).write_bytes(text)
        else:
            (d / name).write_text(text, encoding="utf-8")
    script = f". '{WT / 'lib/folder_rules.ps1'}'; Write-Output ((@(Get-SecretFiles '{d}') | Sort-Object) -join '|')"
    got = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                         capture_output=True, env=env, timeout=60).stdout.decode("cp949", "replace").strip()
    got = sorted(x for x in got.split("|") if x)
    good = got == sorted(want)
    ok += good
    bad += not good
    print(("PASS " if good else "FAIL ") + label + ("" if good else f"  -> {got}"))


secrets("secrets inside subfolders are found", {"api/.env": "A=1", "src/config/key.pem": "x", "index.html": "x"}, ["api/.env", "src/config/key.pem"])
secrets("library folders are not searched", {"node_modules/p/.env": "x", ".git/.env": "x", ".vercel/.env": "x", ".next/.env": "x", "venv/x.pem": "x"}, [])
secrets("other common secret names", {".envrc": "x", "secrets.json": "{}", "my-app-firebase-adminsdk-ab1.json": "{}", ".npmrc": "//registry.npmjs.org/:_authToken=abc"},
        [".envrc", ".npmrc", "my-app-firebase-adminsdk-ab1.json", "secrets.json"])
secrets("a plain .npmrc is not called secret", {".npmrc": "legacy-peer-deps=true", ".env.example": "A=", "package.json": "{}"}, [])
secrets("wildcards in .vercelignore are understood", {".env": "x", ".env.production": "x", "a.pem": "x", "sub/b.pem": "x", ".vercelignore": ".env*\n*.pem\n"}, [])
secrets("a folder listed in .vercelignore is skipped", {"private/.env": "x", ".vercelignore": "private/\n"}, [])
secrets("a re-included file is still asked about", {".env": "x", ".vercelignore": ".env\n!.env\n"}, [".env"])
secrets("a root-only rule does not hide a nested file", {".env": "x", "api/.env": "x", ".vercelignore": "/.env\n"}, ["api/.env"])

# --- the ignore file must be read exactly as Vercel reads it (bytes as UTF-8, ignore 4.0.6 rules):
#     if the kit reads it more kindly than Vercel does, a secret goes up without a warning
ENV = {".env": "x"}
BOM = b"\xef\xbb\xbf"
secrets("a BOM hides the first rule from Vercel, so it is still asked about", {**ENV, ".vercelignore": BOM + b".env\r\n"}, [".env"])
secrets("a BOM on a comment line leaves later rules working", {**ENV, ".vercelignore": BOM + b"# mine\r\n.env\r\n"}, [])
secrets("a UTF-16 ignore file is not understood by Vercel", {**ENV, ".vercelignore": b"\xff\xfe" + ".env\r\n".encode("utf-16-le")}, [".env"])
secrets("leading spaces are part of a rule for Vercel", {**ENV, ".vercelignore": "  .env\n"}, [".env"])
secrets("trailing spaces are dropped by Vercel", {**ENV, ".vercelignore": ".env   \n"}, [])
secrets("Vercel strips ./ at the start of a rule", {**ENV, ".vercelignore": "./.env\n"}, [])
secrets("an indented # line is not a comment", {**ENV, ".vercelignore": "  # .env\n"}, [".env"])
secrets("a doubled ** rule is not trusted to hide anything", {"a/b/key.pem": "x", ".vercelignore": "**/**/key.pem\n"}, ["a/b/key.pem"])
secrets("**.pem is only a plain * for Vercel in a sub folder", {"src/deep/key.pem": "x", ".vercelignore": "src/**.pem\n"}, ["src/deep/key.pem"])
secrets("a rule starting with ** and no slash is not trusted", {"key.pem": "x", ".vercelignore": "**.pem\n"}, ["key.pem"])
secrets("brackets mean a character set to Vercel, not a file name", {"app/[id]/key.pem": "x", ".vercelignore": "app/[id]/key.pem\n"}, ["app/[id]/key.pem"])
secrets("a doubled slash rule is not trusted", {"key.pem": "x", ".vercelignore": "//key.pem\n"}, ["key.pem"])
secrets("ordinary ** rules still work", {"a/b/key.pem": "x", "logs/x/.env": "x", ".vercelignore": "a/**/key.pem\nlogs/**\n"}, [])
secrets("a space after the slash makes Vercel apply the rule at the top only", {"x/keys/a.pem": "x", "keys/b.pem": "x", ".vercelignore": "keys/ \n"}, ["x/keys/a.pem"])
secrets("a Korean folder rule written as UTF-8 works", {"\ube44\ubc00/key.pem": "x", ".vercelignore": "/\ube44\ubc00/key.pem\n"}, [])

# --- Vercel puts the user's rules after its own list, so a '!' line can bring .env.local back
LOCAL = {".env.local": "x", "sub/.env.production.local": "x"}
secrets(".env.local stays left out when there is no ! line", {**LOCAL, ".vercelignore": "notes.txt\n"}, [])
secrets("a ! line can bring .env.local back, so it is asked about", {**LOCAL, ".vercelignore": "!.env*\n"}, [".env.local", "sub/.env.production.local"])
secrets("a ./! line counts too", {".env.local": "x", ".vercelignore": "./!.env.local\n"}, [".env.local"])
secrets("a ! line in .nowignore counts too", {".env.local": "x", ".nowignore": "!*.local\n"}, [".env.local"])
secrets("an indented ! is not a re-include for Vercel", {".env.local": "x", ".vercelignore": "  !.env.local\n"}, [])
secrets("example env files stay quiet with a ! line", {".env.example": "A=", ".env.local.example": "A=", ".vercelignore": "!.env*\n"}, [])
secrets("with any ! line the kit asks, even if Vercel would still leave it out", {".env.local": "x", "index.html": "x", ".vercelignore": "*\n!index.html\n"}, [".env.local"])

# --- never say "nothing found" about a folder that was not fully looked at
def run_ps(body, use_env=env):
    script = root / f"ps-{uuid.uuid4().hex[:6]}.ps1"
    script.write_text(f". '{WT / 'lib/folder_rules.ps1'}'\n{body}\n", encoding="utf-8-sig")
    done = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
                          capture_output=True, env=use_env, timeout=120)
    return done.stdout.decode("cp949", "replace").strip()


def check(label, good, detail=""):
    global ok, bad
    ok += good
    bad += not good
    print(("PASS " if good else "FAIL ") + label + ("" if good else f"  -> {detail}"))


secrets("a secret many folders down is found", {"a/b/c/d/e/f/g/.env": "x"}, ["a/b/c/d/e/f/g/.env"])
secrets("a folder-only ignore rule does not hide a file of that name", {".env": "x", ".vercelignore": ".env/\n"}, [".env"])
secrets("a folder-only ignore rule still hides what is inside", {"keys/a.pem": "x", "x/keys/b.pem": "x", ".vercelignore": "keys/\n"}, [])
FIVE = {"a.pem": "x", "b.pem": "x", "c.pem": "x", "d.pem": "x", "e.key": "x"}
secrets("exactly five secret files are all named, nothing more", FIVE, list(FIVE))
secrets("a sixth secret file is announced, not silently dropped", {**FIVE, "api/.env": "x"}, ["+", *FIVE])

big = root / "big"
big.mkdir()
for i in range(8):
    (big / f"f{i}.txt").write_text("x", encoding="utf-8")
got = run_ps(f"$SecretScanLimit = 5; Write-Output (@(Get-SecretFiles '{big}') -join '|')")
check("too many files is reported as not fully checked", got == "*", got)
got = run_ps(f"Write-Output ('[' + (@(Get-SecretFiles '{big}') -join '|') + ']')")
check("a small folder with no secrets reports nothing", got == "[]", got)

locked = root / "locked-site"
(locked / "private").mkdir(parents=True)
subprocess.run(["icacls", str(locked / "private"), "/deny", "*S-1-1-0:(RD)"], capture_output=True, check=True)
got = run_ps(f"Write-Output (@(Get-SecretFiles '{locked}') -join '|')")
subprocess.run(["icacls", str(locked / "private"), "/remove:d", "*S-1-1-0"], capture_output=True)
check("an unreadable folder is reported as not fully checked", got == "*", got)

# the real location cannot be found out, or is this PC reached over the network
site = root / "work/site"
subprocess.run(["cmd", "/c", "mklink", "/J", str(root / "work/link2"), str(site)], capture_output=True, check=True)
unknown = "function Get-RealPath([string]$path, [switch]$Strict) { if ($Strict) { return $null }; return $path }"
got = run_ps(f"{unknown}\nWrite-Output ('[' + (Resolve-Folder '{root / 'work/link2'}' 'C:\\kit').err + ']')")
check("a link whose target is unknown is refused", got == "[folder_link]", got)
got = run_ps(f"{unknown}\nWrite-Output ('[' + (Resolve-Folder '{site}' 'C:\\kit').err + ']')")
check("an ordinary folder is still allowed when the lookup fails", got == "[]", got)
for host in ("localhost", "192.168.0.10", "$env:COMPUTERNAME", "nas-box"):
    fake = f'function Get-RealPath([string]$path, [switch]$Strict) {{ if ($Strict) {{ return "\\\\{host}\\share\\site" }}; return $path }}'
    got = run_ps(f"{fake}\nWrite-Output ('[' + (Resolve-Folder '{site}' 'C:\\kit').err + ']')")
    check(f"a folder that is really on the network ({host}) is refused", got == "[folder_link]", got)
got = run_ps(f"function Test-NetworkDrive([string]$p) {{ return $true }}\nWrite-Output ('[' + (Resolve-Folder '{site}' 'C:\\kit').err + ']')")
check("a network drive is refused even if the lookup gives a local path", got == "[folder_link]", got)
got = run_ps("Write-Output ('[' + (Test-NetworkDrive 'C:\\x') + (Test-SubstDrive 'C:\\x') + ']')")
check("the system drive is neither a network drive nor a subst drive", got == "[FalseFalse]", got)
got = run_ps(f"""$letter = 90..68 | ForEach-Object {{ [char]$_ }} | Where-Object {{ -not (Test-Path ([string]$_ + ':\\')) }} | Select-Object -First 1
subst "$($letter):" '{root / 'work'}' | Out-Null
try {{ {unknown}
Write-Output ('[' + (Resolve-Folder "$($letter):\\site" 'C:\\kit').err + ']') }} finally {{ subst "$($letter):" /D | Out-Null }}""")
check("a subst drive whose target is unknown is refused", got == "[folder_link]", got)
os.rmdir(root / "work/link2")

print(f"\n{ok} passed, {bad} failed")
sys.exit(1 if bad else 0)
