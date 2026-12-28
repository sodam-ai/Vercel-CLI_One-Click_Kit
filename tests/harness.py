# Test harness: copies the kit's lib into a sandbox, puts fake vercel/npm on PATH, starts the real server.
import json, os, shutil, subprocess, time, uuid, urllib.request, urllib.error
from pathlib import Path

QA = Path(__file__).resolve().parent
WT = QA.parent
NODE_DIR = Path(shutil.which("node")).parent

FAKE_VC = r"""
const fs=require('fs'),path=require('path');
const log=process.env.FAKE_LOG, a=process.argv.slice(2);
if(a.includes('--version')){console.log(process.env.FAKE_VERSION||'99.0.0');process.exit(0)}
if(process.env.FAKE_EARLY==='1'){process.exit(1)}
let stdin=''; try{stdin=fs.readFileSync(0,'utf8')}catch(e){}
fs.appendFileSync(log, JSON.stringify({tool:'vercel',args:a,cwd:process.cwd(),stdin})+'\n');
if(a[0]==='login'&&process.env.FAKE_LOGIN==='ok'){const d=path.join(process.env.APPDATA,'com.vercel.cli','Data');fs.mkdirSync(d,{recursive:true});fs.writeFileSync(path.join(d,'auth.json'),'{"token":"x"}');console.log('Signed in');process.exit(0)}
if(a[0]==='login'){process.stderr.write('  Visit https://vercel.com/oauth/device?user_code=ABCD-EFGH\n');setTimeout(()=>{},60000);return}
if(a[0]==='teams'){console.log('team-one  팀 하나');process.exit(0)}
if(process.env.FAKE_FAIL==='1'){console.error('Error: boom');process.exit(1)}
if(process.env.FAKE_SAY){console.error(process.env.FAKE_SAY);process.exit(1)}
const opt=(n)=>{const i=a.indexOf(n);return i<0?'':a[i+1]};
const linked=()=>fs.existsSync('.vercel/project.json');
const write=(n)=>{fs.mkdirSync('.vercel',{recursive:true});fs.writeFileSync('.vercel/project.json',JSON.stringify({projectId:'prj_fake',projectName:n}))};
const stop=(m)=>{console.error(m);process.exit(1)};
if(a[0]==='link'){
  if(a.includes('--yes')){
    if(process.env.FAKE_TEAMS==='2'&&!opt('--scope'))stop('missing_scope: Provide --scope explicitly.');
    const n=opt('--project')||path.basename(process.cwd());
    if(!/^[a-z0-9._-]{1,100}$/.test(n)||n.includes('---'))stop('Error: Project names can be up to 100 characters long and must be lowercase.');
    write(n)
  } else write('demo')
}
if(a[0]==='deploy'&&process.env.FAKE_HANG){console.log('Building');setTimeout(()=>{},60000);return}
if(a[0]==='deploy'){
  if(!linked()){ if(a.includes('--yes'))stop('TEST: unattended deploy of an unlinked folder'); write('demo') }
  console.log('https://demo-abc.vercel.app')
}
if(a[0]==='logs'&&!linked())stop("Error: Your codebase isn't linked to a project on Vercel.");
if(a[0]==='whoami'&&process.env.FAKE_BIG){const l='x'.repeat(199)+'\n';for(let i=0;i<10;i++)process.stdout.write(l.repeat(1000));process.stdout.write('THE-END\n');return}
if(a[0]==='whoami'&&process.env.FAKE_TRICKLE){const nap=(ms)=>{const t=performance.now();while(performance.now()-t<ms);};const end=Date.now()+7000;while(Date.now()<end){fs.writeSync(1,'a small line of build output\n');nap(2)}process.exit(0)}
if(a[0]==='ls'){console.log('  https://one-abc.vercel.app\n  https://two-def.vercel.app')}
if(a[0]==='env'&&a[1]==='pull'){fs.writeFileSync('.env.local','NEW=1\n')}
console.log('OK '+a.join(' '));
"""
FAKE_NPM = r"""
const fs=require('fs');
fs.appendFileSync(process.env.FAKE_LOG, JSON.stringify({tool:'npm',args:process.argv.slice(2),cwd:process.cwd()})+'\n');
if(process.env.FAKE_NPM_FAIL==='1'){console.error('npm ERR! boom');process.exit(1)}
if(process.env.FAKE_SHIM&&process.argv[2]==='install'){fs.writeFileSync(process.env.FAKE_SHIM,'@echo off\r\n')}
console.log('npm done');
"""


class Kit:
    def __init__(self, ui=False, fail=False, tab="home", node=True, early=False, version="99.0.0", teams=1, vercel=True, extra=None, home=False):
        self.root = QA / "sandbox" / uuid.uuid4().hex[:8]
        self.kit = self.root / "kit"
        lib = self.kit / "lib"
        lib.mkdir(parents=True)
        for f in ("dash_server.ps1", "dashboard.html", "install_node.ps1", "folder_rules.ps1"):
            if (WT / "lib" / f).exists():
                shutil.copy(WT / "lib" / f, lib / f)
        self.log = self.root / "calls.jsonl"
        self.opened = self.root / "opened.txt"
        fb = self.root / "fakebin"
        self.vercel_wanted = vercel
        for pkg, rel, body, shim in (("vercel", "dist/vc.js", FAKE_VC, "vercel.cmd"),
                                     ("npm", "bin/npm-cli.js", FAKE_NPM, "npm.cmd")):
            p = fb / "node_modules" / pkg / rel
            p.parent.mkdir(parents=True)
            p.write_text(body, encoding="utf-8")
            if pkg != "vercel" or vercel:
                (fb / shim).write_text("@echo off\r\n", encoding="ascii")
        self.fakebin = fb
        self.proj = self.root / "my site"
        self.proj.mkdir()
        (self.proj / "index.html").write_text("<h1>hi</h1>", encoding="utf-8")
        # sandbox-only substitutions: no real browser, no PATH refresh from the registry
        srv = lib / "dash_server.ps1"
        src = srv.read_text(encoding="utf-8-sig")
        src = src.replace("#@@TESTHOOK@@",
                          "function Get-FreshPath { return $env:Path }\n"
                          "function Find-Browser { return 'NONE' }\n"
                          "function Open-Browser($exe, $args_) { return $null }\n"
                          f"function Open-Target($file, $argList) {{ Add-Content -LiteralPath '{self.opened}' -Value ($file + ' ' + ($argList -join ' ')) -Encoding UTF8 }}\n")
        srv.write_text(src, encoding="utf-8-sig")
        self.work = self.root / "work"
        self.work.mkdir()
        env = dict(os.environ)
        sysroot = env.get("SystemRoot", r"C:\Windows")
        path = [str(fb)] + ([str(NODE_DIR)] if node else []) + [sysroot + r"\System32", sysroot + r"\System32\WindowsPowerShell\v1.0"]
        env.update(PATH=os.pathsep.join(path), FAKE_LOG=str(self.log), FAKE_FAIL="1" if fail else "0", FAKE_EARLY="1" if early else "0",
                   FAKE_VERSION=version, FAKE_TEAMS=str(teams),
                   VKIT_DIR=str(self.work), VKIT_ROOT=str(self.kit), VKIT_TAB=tab)
        for key in ("APPDATA", "LOCALAPPDATA"):
            (self.root / key).mkdir()
            env[key] = str(self.root / key)
        if home:
            (self.root / "HOME").mkdir()
            env["USERPROFILE"] = str(self.root / "HOME")
        env.pop("Path", None)
        env["PATH"] = os.pathsep.join(path)
        env.update(extra or {})
        if not vercel:
            env["FAKE_SHIM"] = str(fb / "vercel.cmd")
        ps = sysroot + r"\System32\WindowsPowerShell\v1.0\powershell.exe"
        self.proc = subprocess.Popen([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(srv)], env=env,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        for _ in range(150):
            if (self.work / "ready").exists():
                break
            if (self.work / "fail").exists() or self.proc.poll() is not None:
                why = (self.work / "fail").read_text() if (self.work / "fail").exists() else self.proc.stdout.read().decode("cp949", "replace")
                raise RuntimeError("server failed: " + why)
            time.sleep(0.2)
        else:
            raise RuntimeError("server not ready")
        port, self.token = (self.work / "ready").read_text(encoding="utf-8-sig").split()
        self.base = f"http://127.0.0.1:{port}"

    def req(self, path, body=None, token=None, host=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        r = urllib.request.Request(self.base + path, data=data, method="GET" if body is None else "POST")
        r.add_header("X-Kit-Token", self.token if token is None else token)
        if host:
            r.add_header("Host", host)
        try:
            with urllib.request.urlopen(r, timeout=30) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if resp.headers["Content-Type"].startswith("application/json") else raw)
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, raw

    def run(self, action, args=None, folder=None, confirm=""):
        return self.req("/api/run", {"action": action, "args": args or {}, "folder": folder or "", "confirm": confirm})

    def wait(self, timeout=20):
        end = time.time() + timeout
        while time.time() < end:
            _, j = self.req("/api/log?from=0")
            if not j["running"]:
                return j
            time.sleep(0.15)
        raise RuntimeError("job did not finish")

    def opened_text(self):
        """What the fake "open" wrote. PowerShell may still hold the file for a moment, so try again."""
        end = time.time() + 10
        while True:
            try:
                return self.opened.read_text(encoding="utf-8-sig")
            except PermissionError:
                if time.time() >= end:
                    raise
                time.sleep(0.1)

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(l) for l in self.log.read_text(encoding="utf-8").splitlines()]

    def close(self):
        try:
            self.req("/api/quit", {})
        except Exception:
            pass
        try:
            self.proc.wait(10)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"], capture_output=True)
