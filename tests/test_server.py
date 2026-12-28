import http.client, os, re, subprocess, sys, time
from harness import Kit

PASS, FAIL = [], []


def check(name, cond, info=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {info}"))


k = Kit()
try:
    p = str(k.proj)
    # --- access control
    check("wrong token rejected", k.req("/api/state", token="x")[0] == 403)
    check("wrong host rejected", k.req("/api/state", host="evil.example:80")[0] == 403)
    s, page = k.req("/?k=" + k.token)
    check("page served with token injected", s == 200 and k.token in page and "__KIT_" not in page, s)

    # --- state
    s, st = k.req("/api/state", {"folder": p})
    check("state reports tools", st["node"]["ok"] and st["vercel"]["ok"] and st["vercel"]["version"] == "99.0.0", st)
    check("state reports folder", st["folder"]["ok"] and not st["folder"]["linked"] and "index.html" in st["folder"]["files"], st["folder"])

    # --- folder guard: nothing may run for these
    before = len(k.calls())
    kit = str(k.kit)
    for label, bad in [("file instead of folder", p + "\\index.html"), ("kit folder", kit), ("inside kit", kit + "\\lib"),
                       ("parent of kit", str(k.kit.parent)), ("drive root", "C:\\"), ("user profile", os.environ["USERPROFILE"]),
                       ("windows", os.environ["SystemRoot"]), ("wildcard", "C:\\Windows\\*"), ("relative", "lib"),
                       ("unc", "\\\\server\\share"), ("missing", p + "-nope"), ("empty", "")]:
        s, j = k.run("deploy-prod", folder=bad, confirm="YES")
        check(f"deploy refused: {label}", s == 400 and j["err"].startswith("folder"), (s, j))
    check("refused deploys ran nothing", len(k.calls()) == before, k.calls())

    # --- first upload: one request, no typed words, a safe unused name, never a silent match by folder name
    _, st = k.req("/api/state", {"folder": p})
    name = st["folder"].get("suggestedName", "")
    check("a safe site name is suggested", bool(re.fullmatch(r"my-site-[a-z0-9]{4}", name)), name)
    check("the suggestion does not change between looks", k.req("/api/state", {"folder": p})[1]["folder"].get("suggestedName") == name)
    check("a current Vercel is not called old", st["vercel"].get("old") is False, st["vercel"])
    n = len(k.calls())
    s, j = k.run("deploy-prod", folder=p)
    k.wait()
    got = [c["args"] for c in k.calls()[n:]]
    check("first upload links by name then deploys, with no confirmation",
          s == 200 and [g[0] for g in got] == ["link", "deploy"] and got[0][:4] == ["link", "--yes", "--project", name] and got[1][:3] == ["deploy", "--prod", "--yes"], (s, j, got))
    check("both steps run in the chosen folder", all(os.path.samefile(c["cwd"], p) for c in k.calls()[n:]), k.calls()[n:])
    check("no team flag when none is saved", all("--scope" not in g for g in got), got)
    n = len(k.calls())
    s, j = k.run("deploy-preview", folder=p)
    k.wait()
    check("a linked folder deploys in one step", s == 200 and [c["args"][0] for c in k.calls()[n:]] == ["deploy"], (s, j, k.calls()[n:]))

    def folder(nm):
        d = k.root / nm
        d.mkdir()
        (d / "index.html").write_text("x")
        return str(d)

    d = folder("shop")
    n = len(k.calls())
    s, j = k.run("deploy-preview", {"siteName": "my-shop"}, folder=d)
    k.wait()
    check("a typed site name is used", s == 200 and k.calls()[n]["args"][:4] == ["link", "--yes", "--project", "my-shop"], (s, j, k.calls()[n:]))
    d = folder("bad names")
    n = len(k.calls())
    for bad in ["My Site", "a---b", "--token=x", "a b", "-x"]:
        s, j = k.run("deploy-preview", {"siteName": bad}, folder=d)
        check(f"bad site name refused: {bad}", s == 400 and j["err"] == "sitename", (s, j))
    check("bad site names ran nothing", len(k.calls()) == n, k.calls()[n:])
    ko = folder("내 홈페이지")
    _, st = k.req("/api/state", {"folder": ko})
    check("a Korean folder name gets a usable name", bool(re.fullmatch(r"site-[a-z0-9]{4}", st["folder"].get("suggestedName", ""))), st["folder"])
    n = len(k.calls())
    s, j = k.run("link", folder=ko)
    k.wait()
    check("the connect button uses a safe name too", s == 200 and re.fullmatch(r"site-[a-z0-9]{4}", k.calls()[n]["args"][3]) is not None, k.calls()[n:])
    s, j = k.run("pull", folder=folder("never linked"))
    check("pulling settings needs a linked folder", s == 400 and j["err"] == "not_linked", (s, j))

    # --- the saved team is passed along, so nothing has to be asked
    cfg = k.root / "APPDATA" / "com.vercel.cli" / "Data"
    cfg.mkdir(parents=True, exist_ok=True)
    (cfg / "config.json").write_text('{"currentTeam": "team_abc123"}')
    n = len(k.calls())
    k.run("deploy-preview", folder=folder("team site"))
    k.wait()
    a = k.calls()[n]["args"]
    check("the saved team is used for the first upload", "--scope" in a and a[a.index("--scope") + 1] == "team_abc123", a)
    (cfg / "config.json").write_text('{"currentTeam": "x & calc"}')
    n = len(k.calls())
    k.run("deploy-preview", folder=folder("odd team"))
    k.wait()
    check("a strange saved team value is ignored", "--scope" not in k.calls()[n]["args"], k.calls()[n]["args"])
    (cfg / "config.json").unlink()

    # --- things that can be undone run at once
    for act, args in [("promote", {"url": "a.vercel.app"}), ("rollback", {"url": "a.vercel.app"}), ("redeploy", {"url": "a.vercel.app"})]:
        s, j = k.run(act, args, folder=p)
        k.wait()
        check(f"{act} runs without a confirmation", s == 200 and k.calls()[-1]["args"][:2] == [act, "a.vercel.app"], (s, j))
    s, j = k.run("alias", {"url": "a.vercel.app", "domain": "www.ex.com"})
    k.wait()
    check("alias runs without a confirmation", s == 200 and k.calls()[-1]["args"][:2] == ["alias", "set"], (s, j))
    s, j = k.run("domains-add", {"domain": "www.ex.com"}, folder=p)
    k.wait()
    check("domain add runs without a confirmation", s == 200 and k.calls()[-1]["args"][:2] == ["domains", "add"], (s, j))

    # "domains add <name>" alone only registers it on the account; naming the project is what connects the site
    def linked_folder(label, body):
        d = folder(label)
        os.makedirs(os.path.join(d, ".vercel"))
        with open(os.path.join(d, ".vercel", "project.json"), "w", encoding="utf-8") as f:
            f.write(body)
        return d

    for label, body, want in (("name link", '{"projectId":"prj_abc","projectName":"my-shop"}', "my-shop"),
                              ("id only link", '{"projectId":"prj_abc"}', "prj_abc")):
        s, j = k.run("domains-add", {"domain": "ex.com"}, folder=linked_folder(label, body))
        if s == 200:
            k.wait()
        got = k.calls()[-1]["args"][:4]
        check(f"domain add names the folder's project ({label})", s == 200 and got == ["domains", "add", "ex.com", want], (s, j, got))
    n = len(k.calls())
    s, j = k.run("domains-add", {"domain": "ex.com"}, folder=linked_folder("broken link", "{}"))
    if s == 200:
        k.wait()
    check("domain add without a readable project says it is not connected", s == 400 and j["err"] == "not_linked" and len(k.calls()) == n, (s, j))
    s, j = k.run("logs", {"url": "a.vercel.app"}, folder=p)
    r = k.wait()
    check("logs succeed from the linked folder", s == 200 and r["rc"] == 0 and os.path.samefile(k.calls()[-1]["cwd"], p), (s, j, r, k.calls()[-1]))
    check("logs use the current form", k.calls()[-1]["args"][:3] == ["logs", "--deployment", "a.vercel.app"], k.calls()[-1]["args"])
    n = len(k.calls())
    s, j = k.run("logs", {"url": "a.vercel.app"}, folder=folder("no link yet"))
    check("logs from a folder that is not connected say so", s == 400 and j["err"] == "not_linked" and len(k.calls()) == n, (s, j))
    s, j = k.run("logs", {"url": "a.vercel.app"})
    check("logs with no folder ask for one", s == 400 and j["err"] == "folder_required" and len(k.calls()) == n, (s, j))

    # --- things that cannot be undone still need one button press
    for act, args, nm in [("remove", {"url": "a.vercel.app"}, "a.vercel.app"), ("domains-rm", {"domain": "ex.com"}, "ex.com"),
                          ("env-rm", {"name": "API_KEY", "target": "preview"}, "API_KEY")]:
        n = len(k.calls())
        s, j = k.run(act, args, folder=p)
        check(f"{act} does not run without the button", s == 400 and j["err"] == "confirm" and len(k.calls()) == n, (s, j))
        s, j = k.run(act, args, folder=p, confirm="OK")
        k.wait()
        a = k.calls()[-1]["args"]
        check(f"{act} passes --confirm-name", s == 200 and "--confirm-name" in a and a[a.index("--confirm-name") + 1] == nm, (s, j, a))
    check("env delete names the environment with the current form", k.calls()[-1]["args"][:5] == ["env", "rm", "API_KEY", "--environment", "preview"], k.calls()[-1]["args"])
    args = {"name": "API_KEY", "target": "production", "value": "v", "overwrite": True}
    n = len(k.calls())
    s, j = k.run("env-add", args, folder=p)
    check("env overwrite does not run without the button", s == 400 and j["err"] == "confirm" and len(k.calls()) == n, (s, j))
    s, j = k.run("env-add", args, folder=p, confirm="OK")
    k.wait()
    a = k.calls()[-1]["args"]
    check("env overwrite runs after the button", s == 200 and "--force" in a and a[:5] == ["env", "add", "API_KEY", "--environment", "production"], (s, j, a))

    # --- receiving env vars keeps the old file without asking
    (k.proj / ".env.local").write_text("MINE=hand-written\n")
    s, j = k.run("env-pull", folder=p)
    k.wait()
    kept = list((k.proj / ".vercel").glob("env-backup-*.local"))
    check("env pull runs at once", s == 200 and (k.proj / ".env.local").read_text() == "NEW=1\n", (s, j))
    check("the previous .env.local is kept inside .vercel", len(kept) == 1 and kept[0].read_text() == "MINE=hand-written\n", kept)

    # --- a parent folder linked as a repository would be uploaded whole
    mono = k.root / "mono"
    (mono / ".vercel").mkdir(parents=True)
    (mono / ".vercel" / "repo.json").write_text("{}")
    (mono / "site").mkdir()
    n = len(k.calls())
    s, j = k.run("deploy-prod", folder=str(mono / "site"), confirm="YES")
    check("folder under a repo-linked parent is refused", s == 400 and j["err"] == "folder_repo" and len(k.calls()) == n, (s, j))

    # --- input validation
    before = len(k.calls())
    for act, args in [("inspect", {"url": "--token=x"}), ("inspect", {"url": "a.app & calc"}), ("domains-add", {"domain": "x\" & calc"}),
                      ("domains-add", {"domain": "-x.com"}), ("env-add", {"name": "A B", "target": "preview", "value": "v"}),
                      ("env-add", {"name": "A", "target": "prod;x", "value": "v"}), ("env-add", {"name": "A", "target": "preview", "value": ""}),
                      ("switch", {"name": "a b"}), ("nope", {})]:
        s, j = k.run(act, args, folder=p, confirm="YES")
        check(f"rejects bad input {act} {args}", s == 400, (s, j))
    check("bad input ran nothing", len(k.calls()) == before)

    for odd in (123, True, ["a", "b"], {"k": "v"}):
        s, j = k.run("env-add", {"name": "A", "target": "preview", "value": odd}, folder=p)
        if s == 200:
            k.wait()
        check(f"a secret value that is not text is refused ({type(odd).__name__})", s == 400 and j["err"] == "value", (s, j))

    # --- the size limit also holds when a request does not announce its length
    conn = http.client.HTTPConnection("127.0.0.1", int(k.base.rsplit(":", 1)[1]), timeout=30)
    try:
        pieces = iter([b'{"action":"nothing","pad":"'] + [b"a" * 65536] * 8 + [b'"}'])
        conn.request("POST", "/api/run", body=pieces, headers={"X-Kit-Token": k.token})
        text = conn.getresponse().read().decode("utf-8")
    except (OSError, http.client.HTTPException) as err:
        text = "connection closed: " + type(err).__name__
    finally:
        conn.close()
    check("512 KB sent without a length is refused as too large", "body-too-large" in text or text.startswith("connection closed"), text[:100])
    check("the server still answers after it", k.req("/api/ping")[0] == 200)

    # --- secret goes through stdin only
    secret = "s3cr3t-&|<>\"%PATH% 한글"
    s, j = k.run("env-add", {"name": "API_KEY", "target": "production", "value": secret}, folder=p)
    log = k.wait()
    c = k.calls()[-1]
    check("env value arrives on stdin unchanged", c["stdin"].rstrip("\r\n") == secret, repr(c["stdin"]))
    check("env value not on command line", all(secret not in a for a in c["args"]), c["args"])
    check("env value not in the on-screen log", "s3cr3t" not in log["text"], log["text"])

    # --- global commands must not run inside the kit folder
    s, j = k.run("domains-ls")
    k.wait()
    check("global command runs outside the kit", s == 200 and not k.calls()[-1]["cwd"].lower().startswith(kit.lower()), k.calls()[-1])
    s, j = k.run("link", folder="")
    check("link requires a folder", s == 400 and j["err"] == "folder_required", (s, j))

    # --- korean output survives
    s, j = k.run("teams")
    log = k.wait()
    check("utf-8 output decoded", "팀 하나" in log["text"], log["text"])

    # --- login: url surfaced while the command waits, and it can be stopped
    s, j = k.run("login")
    url = ""
    for _ in range(40):
        _, log = k.req("/api/log?from=0")
        url = log.get("authUrl") or ""
        if url:
            break
        time.sleep(0.2)
    check("login url surfaced", url == "https://vercel.com/oauth/device?user_code=ABCD-EFGH" and log["running"], log)
    s, j = k.run("whoami")
    check("second job while busy is refused", s == 409, (s, j))
    k.req("/api/stop", {})
    log = k.wait()
    check("stop ends the waiting login", not log["running"])

    # --- uninstall
    n = len(k.calls())
    s, j = k.run("uninstall")
    k.wait()
    got = [(c["tool"], c["args"][0]) for c in k.calls()[n:]]
    check("uninstall = logout then npm uninstall", got == [("vercel", "logout"), ("npm", "uninstall")], got)
    s, j = k.run("install")
    k.wait()
    c = k.calls()[-1]
    check("install = npm install -g vercel@latest", c["tool"] == "npm" and c["args"][:3] == ["install", "-g", "vercel@latest"], c)

    # --- open
    s, j = k.req("/api/open", {"kind": "url", "url": "file:///c:/windows"})
    check("open refuses non-https", s == 400, (s, j))
    s, j = k.req("/api/open", {"kind": "url", "url": "https://vercel.com/dashboard"})
    check("open https", s == 200 and "https://vercel.com/dashboard" in k.opened_text(), (s, j))
    s, j = k.req("/api/open", {"kind": "terminal", "what": "dev", "folder": p})
    check("dev opens a terminal", s == 200 and "vc.js" in k.opened_text(), (s, j))
finally:
    k.close()
check("server exits on quit", k.proc.poll() is not None)

# --- small output that never pauses must not freeze the server
e = Kit(extra={"FAKE_TRICKLE": "1"})
try:
    e.run("whoami")
    time.sleep(1.5)
    worst = 0.0
    for _ in range(5):
        t = time.time()
        e.req("/api/log?from=0")
        worst = max(worst, time.time() - t)
        time.sleep(0.2)
    check("the window keeps answering while output trickles in", worst < 0.7, f"slowest answer {worst:.2f}s")
    e.wait(40)
finally:
    e.close()

# --- secret files that Vercel would upload: one button press first
e = Kit()
try:
    p = str(e.proj)
    for name in [".env", "server.pem", "my-service-account.json", ".env.local", ".env.production.local", ".env.example", "package.json"]:
        (e.proj / name).write_text("x")
    _, st = e.req("/api/state", {"folder": p})
    check("secret files that would be uploaded are named", sorted(st["folder"].get("secrets", [])) == [".env", "my-service-account.json", "server.pem"], st["folder"].get("secrets"))
    s, j = e.run("deploy-preview", folder=p)
    check("uploading them needs the button", s == 400 and j["err"] == "confirm" and e.calls() == [], (s, j, e.calls()))
    if s == 200:
        e.wait()
    n = len(e.calls())
    s, j = e.run("deploy-preview", folder=p, confirm="OK")
    e.wait()
    check("after the button the upload runs", s == 200 and e.calls()[-1]["args"][0] == "deploy", (s, j, e.calls()[n:]))
    (e.proj / ".vercelignore").write_text("/.env\nserver.pem\n# note\nmy-service-account.json\n")
    _, st = e.req("/api/state", {"folder": p})
    s, j = e.run("deploy-preview", folder=p)
    check("files listed in .vercelignore are not asked about", st["folder"].get("secrets") == [] and s == 200, (st["folder"].get("secrets"), s, j))
    e.wait()
finally:
    e.close()

# --- a long build log must not hold the command back (the command waits while nobody reads)
e = Kit(extra={"FAKE_BIG": "1"})
try:
    started = time.time()
    e.run("whoami")
    try:
        log = e.wait(25)
        check("2 MB of output is read quickly", log["rc"] == 0 and "THE-END" in log["text"] and time.time() - started < 15, (log["rc"], round(time.time() - started, 1)))
    except RuntimeError as exc:
        check("2 MB of output is read quickly", False, exc)
finally:
    e.close()

# --- CLI quits before reading a large secret: the job must still finish
e = Kit(early=True)
try:
    (e.proj / ".vercel").mkdir()
    (e.proj / ".vercel" / "project.json").write_text('{"projectId":"p","projectName":"n"}')
    # Vercel reads one block of at most 65536 bytes: anything longer must be refused, not cut
    s, j = e.run("env-add", {"name": "BIG", "target": "preview", "value": "가" * 30000}, folder=str(e.proj))
    check("a value too large for Vercel is refused (counted in bytes)", s == 400 and j["err"] == "value_long", (s, j))
    if s == 200:
        e.wait()
    s, j = e.run("env-add", {"name": "BIG", "target": "preview", "value": "x" * 50000}, folder=str(e.proj))
    try:
        log = e.wait(15)
        check("job with unread input finishes", not log["running"], log)
    except RuntimeError as exc:
        check("job with unread input finishes", False, (s, j, exc))
finally:
    e.close()
check("server exits after that job", e.proc.poll() is not None)

# --- failure is reported, and a failed logout does not stop uninstall
k = Kit(fail=True)
try:
    s, j = k.run("whoami")
    log = k.wait()
    check("failing command reports rc != 0", log["rc"] == 1 and "boom" in log["text"], log)
    k.run("uninstall")
    k.wait()
    check("uninstall continues after logout failure", k.calls()[-1]["tool"] == "npm", k.calls()[-1])
finally:
    k.close()

# --- an old Vercel is reported, and the delete commands it cannot do are not sent
k = Kit(version="64.0.0")
try:
    _, st = k.req("/api/state", {"folder": ""})
    check("old Vercel is reported", st["vercel"].get("old") is True, st["vercel"])
    n = len(k.calls())
    s, j = k.run("remove", {"url": "a.vercel.app"}, confirm="OK")
    check("old Vercel: delete asks for an update instead", s == 400 and j["err"] == "old_vercel" and len(k.calls()) == n, (s, j))
finally:
    k.close()

# --- several teams and none saved: the link step is refused and nothing gets deployed
k = Kit(teams=2)
try:
    s, j = k.run("deploy-prod", folder=str(k.proj))
    done = k.wait()
    got = [c["args"][0] for c in k.calls()]
    check("a refused link never goes on to deploy", s == 200 and got == ["link"], (s, j, got))
    check("the reason reaches the screen", "missing_scope" in str(done), str(done)[-300:])
finally:
    k.close()

# --- an already linked folder is never re-linked, and only the settings of the sign-in in use are read
k = Kit()
try:
    linked = k.root / "linked site"
    (linked / ".vercel").mkdir(parents=True)
    (linked / "index.html").write_text("x")
    (linked / ".vercel" / "project.json").write_text('{"projectId": "prj_old", "orgId": "usr_old"}')
    n = len(k.calls())
    s, j = k.run("link", folder=str(linked))
    check("the connect button leaves a linked folder alone", s == 400 and j["err"] == "already_linked" and len(k.calls()) == n, (s, j))
    live = k.root / "APPDATA" / "com.vercel.cli" / "Data"
    stale = k.root / "LOCALAPPDATA" / "com.vercel.cli" / "Data"
    for d in (live, stale):
        d.mkdir(parents=True, exist_ok=True)
    (live / "auth.json").write_text('{"token": "not-a-real-token"}')
    (stale / "config.json").write_text('{"currentTeam": "team_stale999"}')
    k.wait()
    n = len(k.calls())
    k.run("deploy-preview", folder=str(k.proj))
    k.wait()
    a = k.calls()[n]["args"]
    check("a team left over in another settings folder is ignored", a[0] == "link" and "--scope" not in a, a)
finally:
    k.close()

# --- sign-out fails while removing: say so, and "delete the sign-in too" must really delete it
for purge in (False, True):
    k = Kit(fail=True, home=True)
    try:
        d = k.root / "APPDATA" / "com.vercel.cli" / "Data"
        d.mkdir(parents=True)
        (d / "auth.json").write_text('{"token": "not-a-real-token"}')
        (d / "config.json").write_text("{}")
        (d.parent / "keep.txt").write_text("x")
        cfg = k.root / "HOME" / ".vercel"
        cfg.mkdir(parents=True)
        k.run("uninstall", {"purge": purge})
        text = k.wait()["text"]
        if purge:
            check("purge removes the sign-in that sign-out left behind",
                  not (d / "auth.json").exists() and not (d / "config.json").exists() and not cfg.exists() and (d.parent / "keep.txt").exists(),
                  list(k.root.rglob("*.json")))
            check("and says the sign-out itself failed", "[kit] sign-in-removed-locally" in text, text[-300:])
        else:
            check("without purge the sign-in is kept", (d / "auth.json").exists() and cfg.exists())
            check("and the screen is told it is still there", "[kit] sign-in-left" in text, text[-300:])
    finally:
        k.close()

# --- no node: state says so, commands are refused
k = Kit(node=False)
try:
    _, st = k.req("/api/state", {"folder": ""})
    check("state without node", not st["node"]["ok"] and not st["vercel"]["ok"], st)
    s, j = k.run("whoami")
    check("command refused without tools", s == 400 and j["err"] == "not_installed", (s, j))
finally:
    k.close()

# --- F5 sends the same goodbye as closing the window; the new page's first ping is 5 seconds
#     later, and reading the folder can take longer than that
k = Kit()
try:
    k.req("/api/bye", {})
    time.sleep(1)
    k.req("/api/state", {"folder": ""})
    time.sleep(7)
    check("a window that reloads keeps the kit running", k.proc.poll() is None)
finally:
    k.close()

k = Kit()
try:
    k.req("/api/bye", {})
    try:
        k.proc.wait(15)
    except subprocess.TimeoutExpired:
        pass
    check("a window that closes still ends the kit", k.proc.poll() is not None)
finally:
    k.close()

print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
