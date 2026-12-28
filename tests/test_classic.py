"""Console-menu fallback: run lib/classic.ps1 with piped answers and a fake vercel."""
import json, os, subprocess, sys, shutil, uuid
from pathlib import Path
from harness import WT, QA, FAKE_VC, NODE_DIR

PASS, FAIL = [], []


def check(name, cond, info=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {info}"))


root = QA / "sandbox" / ("c" + uuid.uuid4().hex[:7])
kit = root / "kit"
shutil.copytree(WT / "lib", kit / "lib")
fb = root / "fakebin"
(fb / "node_modules" / "vercel" / "dist").mkdir(parents=True)
(fb / "node_modules" / "vercel" / "dist" / "vc.js").write_text(FAKE_VC, encoding="utf-8")
(fb / "vercel.cmd").write_text('@node "%~dp0node_modules\\vercel\\dist\\vc.js" %*\r\n', encoding="ascii")
proj = root / "site [v2]"
proj.mkdir()
(proj / "index.html").write_text("x")
log = root / "calls.jsonl"
env = dict(os.environ)
env.pop("Path", None)
sysroot = os.environ.get("SystemRoot", r"C:\Windows")
env["PATH"] = os.pathsep.join([str(fb), str(NODE_DIR), sysroot + r"\System32", sysroot + r"\System32\WindowsPowerShell\v1.0"])
env["FAKE_LOG"] = str(log)
(root / "lad").mkdir()
env["LOCALAPPDATA"] = str(root / "lad")


def run(what, answers):
    if log.exists():
        log.unlink()
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(kit / "lib" / "classic.ps1"), what],
                       input=("\r\n".join(answers) + "\r\n").encode("cp949"), capture_output=True, env=env, cwd=kit, timeout=60)
    calls = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    return r.stdout.decode("utf-8", "replace") + r.stderr.decode("cp949", "replace"), calls


p = str(proj)
for label, bad in [("a file", p + "\\index.html"), ("the kit folder", str(kit)), ("a wildcard", str(root) + "\\*"),
                   ("the user folder", os.environ["USERPROFILE"]), ("a missing folder", p + "x")]:
    out, calls = run("deploy-preview", [bad, "", ""])
    check(f"classic deploy refuses {label}", calls == [], (calls, out[-300:]))

out, calls = run("deploy-preview", [f'"{p}"'])
check("classic first upload runs right after the folder, no typed word",
      len(calls) == 1 and "--prod" not in calls[0]["args"] and os.path.samefile(calls[0]["cwd"], p), (calls, out[-400:]))
check("classic first upload says it becomes public", "누구나" in out, out[-500:])
out, calls = run("deploy-prod", [""])
check("classic production: Enter for the last folder is enough", len(calls) == 1 and "--prod" in calls[0]["args"] and os.path.samefile(calls[0]["cwd"], p), (calls, out[-400:]))
out, calls = run("env-pull", [""])
check("classic env pull runs in the project folder", len(calls) == 1 and calls[0]["args"] == ["env", "pull"] and os.path.samefile(calls[0]["cwd"], p), (calls, out[-300:]))
for act in ("promote", "rollback", "redeploy"):
    out, calls = run(act, ["a.vercel.app"])
    check(f"classic {act} runs after the address alone", [c["args"][:2] for c in calls] == [[act, "a.vercel.app"]], (calls, out[-300:]))
    out, calls = run(act, ["", ""])
    check(f"classic {act} without an address runs nothing", calls == [], calls)
out, calls = run("redeploy", ["a.vercel.app & calc"])
check("classic refuses a strange address", calls == [], calls)
out, calls = run("alias", ["a.vercel.app", "www.ex.com"])
check("classic alias runs after address and domain", [c["args"] for c in calls] == [["alias", "set", "a.vercel.app", "www.ex.com"]], (calls, out[-300:]))
out, calls = run("domains-add", ["", "www.ex.com"])
check("classic domain add runs after folder and domain", [c["args"] for c in calls] == [["domains", "add", "www.ex.com"]], (calls, out[-300:]))
check("classic domain add in an unconnected folder says it only reaches the account", "계정에만" in out, out[-500:])

(proj / ".env").write_text("KEY=1")
out, calls = run("deploy-preview", [p, ""])
check("classic: secrets are named and Enter cancels", calls == [] and ".env" in out, (calls, out[-500:]))
out, calls = run("deploy-prod", [p, "y"])
check("classic: after Y the upload runs", len(calls) == 1 and "--prod" in calls[0]["args"], (calls, out[-500:]))
(proj / ".env").unlink()

(proj / ".vercel").mkdir(exist_ok=True)
(proj / ".vercel" / "project.json").write_text('{"projectId":"p","projectName":"n"}')
out, calls = run("logs", [p, "a.vercel.app"])
check("classic logs run in the connected folder", [c["args"] for c in calls] == [["logs", "--deployment", "a.vercel.app"]] and os.path.samefile(calls[0]["cwd"], p), (calls, out[-500:]))
out, calls = run("domains-add", [p, "www.ex.com"])
check("classic domain add names the folder's project", [c["args"] for c in calls] == [["domains", "add", "www.ex.com", "n"]] and "계정에만" not in out, (calls, out[-300:]))
bare = root / "bare"
bare.mkdir()
(bare / "index.html").write_text("x")
out, calls = run("logs", [str(bare), "a.vercel.app"])
check("classic logs say so when the folder is not connected", calls == [] and "연결" in out, (calls, out[-500:]))

print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
