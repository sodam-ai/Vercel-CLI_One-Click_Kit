"""Drive the console menu (lib/start.ps1) with typed answers: menu 2 -> deploy -> preview -> folder -> YES."""
import json, os, subprocess, shutil, uuid, sys
from harness import WT, QA, FAKE_VC, NODE_DIR

root = QA / "sandbox" / ("s" + uuid.uuid4().hex[:7]); kit = root / "kit"
shutil.copytree(WT / "lib", kit / "lib")
fb = root / "fakebin"; (fb / "node_modules/vercel/dist").mkdir(parents=True)
(fb / "node_modules/vercel/dist/vc.js").write_text(FAKE_VC, encoding="utf-8")
(fb / "vercel.cmd").write_text('@node "%~dp0node_modules\\vercel\\dist\\vc.js" %*\r\n', encoding="ascii")
proj = root / "site"; proj.mkdir(); (proj / "index.html").write_text("x")
sp = kit / "lib/start.ps1"; src = sp.read_text(encoding="utf-8-sig")
a = src.index("function Refresh-Path {"); b = src.index("function ", a + 10)
src = src[:a] + "function Refresh-Path { }\n\n# test\n" + src[b:]
assert src.count("$k = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')") == 1
src = src.replace("$k = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')", "throw 'no-key'")
src = src.replace("[void]$Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')", "")
sp.write_text(src, encoding="utf-8-sig")
env = dict(os.environ); env.pop("Path", None)
sysroot = os.environ.get("SystemRoot", r"C:\Windows")
env["PATH"] = os.pathsep.join([str(fb), str(NODE_DIR), sysroot + r"\System32", sysroot + r"\System32\WindowsPowerShell\v1.0"])
env["FAKE_LOG"] = str(root / "calls.jsonl")
for k in ("APPDATA", "LOCALAPPDATA"):
    (root / k).mkdir(); env[k] = str(root / k)
answers = ["2", "4", "Y", "1", str(proj), "yes", "", "0", "0"]
try:
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(sp)],
                       input=("\r\n".join(answers) + "\r\n").encode("cp949"), capture_output=True, env=env, timeout=60)
    out = r.stdout.decode("utf-8", "replace"); rc = r.returncode
except subprocess.TimeoutExpired as e:
    out = (e.stdout or b"").decode("utf-8", "replace"); rc = "timeout"
log = root / "calls.jsonl"
calls = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
print("exit:", rc)
print("calls:", [(c["args"], os.path.basename(c["cwd"])) for c in calls])
print("result line shown:", "잘 됐어요" in out)
if len(calls) != 1 or not os.path.samefile(calls[0]["cwd"], proj):
    print(out[-1800:]); sys.exit(1)
