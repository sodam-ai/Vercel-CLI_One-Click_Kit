import subprocess
import re, sys, time
from playwright.sync_api import sync_playwright, expect
from harness import Kit

PASS, FAIL = [], []
SHOTS = Kit.__init__.__globals__["QA"] / "shots"
SHOTS.mkdir(exist_ok=True)


def check(name, cond, info=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {info}"))


def done(page, title, text):
    """Wait for this job (not the previous one) to finish."""
    expect(page.locator("#jTitle")).to_have_text(title, timeout=15000)
    expect(page.locator("#jStop")).to_be_hidden(timeout=15000)
    expect(page.locator("#jNote")).to_contain_text(text)


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge")
    k = Kit()
    try:
        page = browser.new_page(viewport={"width": 1200, "height": 900})
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"{k.base}/?k={k.token}")
        expect(page.locator("#chips .chip")).to_have_count(3)
        check("logged-out next step is login", "로그인" in page.inner_text("#nextTitle"), page.inner_text("#nextTitle"))

        auth = k.root / "APPDATA" / "com.vercel.cli" / "Data"
        auth.mkdir(parents=True)
        (auth / "auth.json").write_text('{"token": "not-a-real-token"}')
        page.click("#refresh")
        expect(page.locator("#chips")).to_contain_text("로그인됨")
        check("after login next step is picking a folder", "폴더" in page.inner_text("#nextTitle"))
        check("deploy disabled without a folder", page.is_disabled("#btnPreview") and page.is_disabled("#btnProd"))
        page.screenshot(path=str(SHOTS / "1-home-nofolder.png"), full_page=True)

        page.fill("#folder", str(k.kit))
        page.press("#folder", "Enter")
        expect(page.locator("#folderNote")).to_contain_text("키트")
        check("kit folder shows a Korean reason and keeps deploy disabled", page.is_disabled("#btnProd"))

        page.fill("#folder", str(k.proj))
        page.press("#folder", "Enter")
        expect(page.locator("#files")).to_contain_text("index.html")
        name = page.input_value("#siteName")
        check("first upload: one button, a suggested name, a warning",
              page.inner_text("#btnPreview") == "처음 올리기" and not page.is_visible("#btnProd")
              and re.fullmatch(r"my-site-[a-z0-9]{4}", name) is not None and "누구나" in page.inner_text("#deployNote"), name)
        page.screenshot(path=str(SHOTS / "2-home-ready.png"), full_page=True)
        page.fill("#siteName", "My Shop")
        check("typed name is turned into what Vercel accepts", page.input_value("#siteName") == "my-shop", page.input_value("#siteName"))
        page.click("#btnPreview")
        done(page, "미리보기로 올리기", "끝났어요")
        got = [c["args"] for c in k.calls()]
        check("one click uploads: link by the shown name, then deploy",
              not page.is_visible("#confirmOv") and [g[0] for g in got] == ["link", "deploy"] and got[0][3] == "my-shop", got)
        page.screenshot(path=str(SHOTS / "4-done.png"))
        page.click("#jClose")
        expect(page.locator("#btnPreview")).to_have_text("미리보기로 올리기")
        check("afterwards both buttons show and the name box is gone", page.is_visible("#btnProd") and not page.is_visible("#siteRow"))
        n = len(k.calls())
        page.click("#btnProd")
        done(page, "진짜 공개로 올리기", "끝났어요")
        check("going live is one click", not page.is_visible("#confirmOv") and k.calls()[n]["args"][:2] == ["deploy", "--prod"], k.calls()[n:])
        page.click("#jClose")

        page.click("[data-tab=manage]")
        page.click("[data-run=ls]")
        expect(page.locator("#jLinks button")).to_have_count(2)
        page.click("#jLinks button >> text=two-def.vercel.app")
        check("an address from the list fills the box", page.input_value("#url") == "two-def.vercel.app" and not page.is_visible("#jobOv"))
        page.click("[data-run=inspect]")
        expect(page.locator("#jNote")).to_contain_text("잘 됐어요")
        page.click("#jClose")

        n, seen = len(k.calls()), len(errors)
        page.click("[data-run=link]")
        expect(page.locator("#jNote")).to_contain_text("이미 연결된")
        advice = page.inner_text("#jNote")
        check("linked folder: the advice keeps the backups and changes the site name",
              "env-backup" in advice and "사이트 이름" in advice and "새로고침" in advice and len(k.calls()) == n, advice)
        # the refusal is a 400 on purpose; the browser logs it, so drop that one entry only
        check("linked folder: nothing but the expected refusal is logged", all("status of 400" in e for e in errors[seen:]), errors[seen:])
        del errors[seen:]
        page.click("#jClose")

        n = len(k.calls())
        page.click("[data-run=remove]")
        expect(page.locator("#confirmOv")).to_be_visible()
        check("delete asks once, with no typing", page.locator("#confirmOv input").count() == 0 and "two-def.vercel.app" in page.inner_text("#cText"))
        check("delete warns that a project name removes the whole project", "프로젝트 전체" in page.inner_text("#cText"), page.inner_text("#cText"))
        page.screenshot(path=str(SHOTS / "3-confirm.png"))
        page.keyboard.press("Enter")
        time.sleep(0.5)
        check("Enter does not delete by accident", not page.is_visible("#confirmOv") and len(k.calls()) == n, k.calls()[n:])
        page.click("[data-run=remove]")
        page.click("#cYes")
        done(page, "배포 삭제", "잘 됐어요")
        check("remove by exact name ran", k.calls()[-1]["args"][:2] == ["remove", "two-def.vercel.app"], k.calls()[-1])
        page.click("#jClose")

        page.fill("#envName", "API_KEY")
        page.fill("#envValue", "top-secret-value")
        page.click("[data-run=env-add]")
        done(page, "환경변수 추가", "잘 됐어요")
        check("secret is cleared and not shown", page.input_value("#envValue") == "" and "top-secret" not in page.content())
        check("secret went to stdin", k.calls()[-1]["stdin"].strip() == "top-secret-value", k.calls()[-1])
        page.screenshot(path=str(SHOTS / "5-manage.png"), full_page=True)
        page.click("#jClose")

        page.fill("#envValue", "new-value")
        page.check("#envForce")
        n = len(k.calls())
        page.click("[data-run=env-add]")
        expect(page.locator("#confirmOv")).to_be_visible()
        check("overwrite asks once", len(k.calls()) == n)
        with page.expect_response("**/api/run"):
            page.click("#cYes")
        for _ in range(100):
            if len(k.calls()) > n:
                break
            time.sleep(0.1)
        expect(page.locator("#jStop")).to_be_hidden(timeout=15000)
        check("overwrite runs after the button", "--force" in k.calls()[-1]["args"], k.calls()[-1])
        page.click("#jClose")
        page.uncheck("#envForce")

        # a multi-line key cannot go into a one-line box: it must be refused, never silently joined
        def paste(text):
            page.evaluate("""t => { const d = new DataTransfer(); d.setData('text/plain', t);
                const box = document.getElementById('envValue'); box.value = ''; box.focus();
                if (box.dispatchEvent(new ClipboardEvent('paste', {clipboardData: d, bubbles: true, cancelable: true}))) {
                    document.execCommand('insertText', false, t.replace(/[\\r\\n]+$/, '').replace(/[\\r\\n]+/g, ' ')); } }""", text)
        paste("-----BEGIN KEY-----\nabc\n-----END KEY-----\n")
        check("a multi-line value is refused with a reason",
              page.input_value("#envValue") == "" and not page.is_visible("#jobOv") and page.locator("#envNote").count() == 1 and "여러 줄" in page.inner_text("#envNote"),
              page.input_value("#envValue"))
        paste("sk_test_one_line\r\n")
        check("one line copied with its line end is accepted", page.input_value("#envValue") == "sk_test_one_line" and page.inner_text("#envNote").strip() == "",
              page.input_value("#envValue"))
        page.fill("#envValue", "")

        dropped = page.evaluate("""() => { const d = new DataTransfer(); d.setData('text/plain', 'line one\\nline two');
            const box = document.getElementById('envValue'); box.value = ''; document.getElementById('envNote').textContent = '';
            return !box.dispatchEvent(new DragEvent('drop', {dataTransfer: d, bubbles: true, cancelable: true})); }""")
        check("dragging a multi-line value in is refused too", dropped and "여러 줄" in page.inner_text("#envNote"), (dropped, page.inner_text("#envNote")))
        n = len(k.calls())
        page.fill("#envName", "BIG_KEY")
        page.fill("#envValue", "x" * 300000)
        page.click("[data-run=env-add]")
        expect(page.locator("#jobOv")).to_be_visible(timeout=15000)
        time.sleep(1.0)
        check("a huge value says it is too long", "64KB" in page.inner_text("#jNote") and len(k.calls()) == n, page.inner_text("#jNote"))
        page.click("#jClose")
        page.fill("#envValue", "")

        # a folder holding secrets: warned on screen, asked once before uploading
        risky = k.root / "with secrets"
        risky.mkdir()
        (risky / "index.html").write_text("x")
        (risky / ".env").write_text("KEY=1")
        page.click("[data-tab=home]")
        page.fill("#folder", str(risky))
        page.press("#folder", "Enter")
        expect(page.locator("#files")).to_contain_text(".env")
        check("secret files are pointed out before uploading", ".env" in page.inner_text("#deployNote") and "비밀 파일" in page.inner_text("#deployNote"), page.inner_text("#deployNote"))
        n = len(k.calls())
        page.click("#btnPreview")
        time.sleep(1.0)
        asked = page.is_visible("#confirmOv")
        check("uploading secrets asks once", asked and ".env" in page.inner_text("#cText") and len(k.calls()) == n, (asked, k.calls()[n:]))
        if asked:
            page.click("#cNo")
        else:
            expect(page.locator("#jStop")).to_be_hidden(timeout=15000)
            page.click("#jClose")
        check("cancel uploads nothing", len(k.calls()) == n, k.calls()[n:])

        # a folder that cannot be looked through completely must not pass as clean
        hidden = k.root / "partly hidden"
        (hidden / "locked").mkdir(parents=True)
        (hidden / "index.html").write_text("x")
        subprocess.run(["icacls", str(hidden / "locked"), "/deny", "*S-1-1-0:(RD)"], capture_output=True, check=True)
        try:
            page.fill("#folder", str(hidden))
            page.press("#folder", "Enter")
            expect(page.locator("#deployNote")).to_contain_text("끝까지 확인하지 못했어요")
            note = page.inner_text("#deployNote")
            check("an unfinished scan is said on screen, without a fake file name", "비밀 파일이 보여요" not in note and "*" not in note, note)
            page.click("#btnPreview")
            time.sleep(1.0)
            asked = page.is_visible("#confirmOv")
            text = page.inner_text("#confirmOv") if asked else ""
            check("an unfinished scan asks before uploading", asked and "끝까지 확인하지 못했어요" in text and "*" not in text and len(k.calls()) == n, (text, k.calls()[n:]))
            if asked:
                page.click("#cNo")
        finally:
            subprocess.run(["icacls", str(hidden / "locked"), "/remove:d", "*S-1-1-0"], capture_output=True)
        page.fill("#folder", str(k.proj))
        page.press("#folder", "Enter")
        expect(page.locator("#files")).to_contain_text("index.html")
        page.click("[data-tab=manage]")

        # the folder shown in the dialog is the folder that is used
        other = k.root / "another site"
        other.mkdir()
        (other / "index.html").write_text("x")
        n = len(k.calls())
        page.click("[data-run=env-rm]")
        expect(page.locator("#confirmOv")).to_be_visible()
        with page.expect_response("**/api/state"):
            page.evaluate("v => { const f = document.getElementById('folder'); f.value = v; f.dispatchEvent(new Event('change')); }", str(other))
        page.click("#cYes")
        done(page, "환경변수 삭제", "잘 됐어요")
        check("delete runs in the folder that was confirmed", k.calls()[-1]["cwd"].lower() == str(k.proj).lower(), k.calls()[-1])
        page.click("#jClose")

        page.click("[data-tab=home]")
        page.click("[data-run=login]")
        expect(page.locator("#jLinks")).to_contain_text("로그인 페이지 열기", timeout=15000)
        time.sleep(0.5)
        check("login page opened once in the real browser", k.opened_text().count("oauth/device") == 1)
        page.click("#jClose")
        check("hidden job leaves a button to come back", page.is_visible("#pill"))
        page.click("#pill")
        page.click("#jStop")
        expect(page.locator("#jNote")).to_contain_text("중지", timeout=15000)
        page.click("#jClose")

        # reloading the window while something runs brings the job back
        page.click("[data-run=login]")
        expect(page.locator("#jStop")).to_be_visible(timeout=15000)
        page.reload()
        try:
            expect(page.locator("#jStop")).to_be_visible(timeout=8000)
            check("reload reattaches to the running job", True)
            page.click("#jStop")
            expect(page.locator("#jNote")).to_contain_text("중지", timeout=15000)
            page.click("#jClose")
        except AssertionError as exc:
            check("reload reattaches to the running job", False, str(exc)[:200])
            k.req("/api/stop", {})

        page.click("[data-tab=install]")
        page.screenshot(path=str(SHOTS / "6-install.png"), full_page=True)
        page.click("[data-tab=remove]")
        page.screenshot(path=str(SHOTS / "7-remove.png"), full_page=True)

        page.set_viewport_size({"width": 400, "height": 800})
        for tab in ("home", "install", "manage", "remove"):
            page.click(f"[data-tab={tab}]")
            w = page.evaluate("document.documentElement.scrollWidth")
            check(f"no sideways scroll at 400px: {tab}", w <= 400, w)
            page.screenshot(path=str(SHOTS / f"m-{tab}.png"), full_page=True)
        check("no console errors or CSP violations", errors == [], errors)
        page.close()
    finally:
        k.close()

    k = Kit(tab="remove", fail=True)
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        check("start tab follows the bat file", page.is_visible("[data-panel=remove]"))
        page.click("[data-run=uninstall]")
        done(page, "Vercel 제거", "잘 됐어요")
        check("uninstall finishes even though logout failed", k.calls()[-1]["tool"] == "npm")
        page.click("#jClose")
        page.click("[data-tab=home]")
        page.click("[data-run=whoami]")
        done(page, "내 계정 확인", "안 됐어요")
        check("failure is explained in Korean", True)
        page.close()
        time.sleep(9)
        check("server ends itself after the window closes", k.proc.poll() is not None)
    finally:
        k.close()
    k = Kit(tab="install", vercel=False)
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        for _ in range(150):
            if any(c["tool"] == "npm" for c in k.calls()):
                break
            time.sleep(0.1)
        check("INSTALL.bat starts installing without a click",
              any(c["tool"] == "npm" and c["args"][:3] == ["install", "-g", "vercel@latest"] for c in k.calls()), k.calls())
        page.close()
    finally:
        k.close()

    # install finishes -> sign-in starts by itself -> the window returns to the start screen
    k = Kit(tab="install", vercel=False, extra={"FAKE_LOGIN": "ok"})
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        expect(page.locator("[data-panel=home]")).to_be_visible(timeout=30000)
        expect(page.locator("#jobOv")).to_be_hidden()
        expect(page.locator("#nextBtn")).to_have_text("폴더 고르기")
        got = [(c["tool"], c["args"][0]) for c in k.calls()]
        check("install, sign-in and back to the start screen with no click", got == [("npm", "install"), ("vercel", "login")], got)
        page.close()
    except AssertionError as exc:
        check("install, sign-in and back to the start screen with no click", False, (str(exc)[:300], k.calls()))
    finally:
        k.close()

    k = Kit(version="64.0.0")
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        expect(page.locator("#nextBtn")).to_have_text("업데이트")
        check("an old Vercel offers one update button", True)
        auth = k.root / "APPDATA" / "com.vercel.cli" / "Data"
        auth.mkdir(parents=True)
        (auth / "auth.json").write_text('{"token": "not-a-real-token"}')
        page.close()
    finally:
        k.close()

    k = Kit()
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        expect(page.locator("#nextBtn")).to_have_text("로그인")
        page.click("#nextBtn")
        expect(page.locator("#jLinks")).to_contain_text("로그인 페이지 열기", timeout=15000)
        check("sign-in is one click", True)
        k.req("/api/stop", {})
        page.close()
    finally:
        k.close()
    # signing in by itself never starts an install
    k = Kit(version="64.0.0", extra={"FAKE_LOGIN": "ok"})
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        page.click("[data-run=login]")
        for _ in range(100):
            if any(c["args"][0] == "login" for c in k.calls()):
                break
            time.sleep(0.2)
        time.sleep(4)
        check("the login button only logs in", not any(c["tool"] == "npm" for c in k.calls()), k.calls())
        page.close()
    finally:
        k.close()

    # a failed automatic install is not repeated by reloading the window
    k = Kit(tab="install", vercel=False, extra={"FAKE_NPM_FAIL": "1"})
    try:
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        expect(page.locator("#jNote")).to_contain_text("안 됐어요", timeout=30000)
        page.reload()
        time.sleep(4)
        tries = sum(c["tool"] == "npm" for c in k.calls())
        check("reloading does not start the install again", tries == 1, k.calls())
        page.close()
    finally:
        k.close()
    # stopping an upload cannot call it back from Vercel, so the screen must not sound as if it did
    k = Kit(extra={"FAKE_HANG": "1"})
    try:
        d = k.root / "APPDATA" / "com.vercel.cli" / "Data"
        d.mkdir(parents=True)
        (d / "auth.json").write_text('{"token": "not-a-real-token"}')
        six = k.root / "six secrets"
        six.mkdir()
        for nm in ("index.html", "a.pem", "b.pem", "c.pem", "d.pem", "e.pem", "f.pem"):
            (six / nm).write_text("x")
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        page.fill("#folder", str(six))
        page.press("#folder", "Enter")
        expect(page.locator("#deployNote")).to_contain_text("비밀 파일")
        note = page.inner_text("#deployNote")
        check("more than five secret files are said on screen", "더 있어요" in note and "+," not in note, note)
        page.click("#btnPreview")
        expect(page.locator("#confirmOv")).to_be_visible(timeout=15000)
        text = page.inner_text("#cText")
        check("the upload question also says there are more", "더 있어요" in text, text)
        page.click("#cYes")
        expect(page.locator("#jLog")).to_contain_text("Building", timeout=15000)
        page.click("#jStop")
        expect(page.locator("#jStop")).to_be_hidden(timeout=15000)
        stopped = page.inner_text("#jNote")
        check("a stopped upload warns that Vercel may still publish it", "계속 만들어지고" in stopped and "배포 목록" in stopped, stopped)
        page.click("#jClose")
        page.click("[data-run=whoami]")
        done(page, "내 계정 확인", "잘 됐어요")
        page.close()
    except AssertionError as exc:
        check("a stopped upload warns that Vercel may still publish it", False, str(exc)[:300])
    finally:
        k.close()
    # advice must fit the action: overwriting is only for secrets, and team names may have "-"
    k = Kit(tab="manage", extra={"FAKE_SAY": "Error: That already exists"})
    try:
        (k.proj / ".vercel").mkdir()
        (k.proj / ".vercel" / "project.json").write_text('{"projectId":"prj_fake","projectName":"demo"}')
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        page.click("[data-tab=home]")
        page.fill("#folder", str(k.proj))
        page.press("#folder", "Enter")
        expect(page.locator("#folderNote")).to_contain_text("연결된", timeout=15000)
        page.click("[data-tab=manage]")

        def told(action, title):
            page.click(f"[data-run={action}]")
            expect(page.locator("#jTitle")).to_have_text(title, timeout=15000)
            expect(page.locator("#jobOv")).to_be_visible()
            expect(page.locator("#jStop")).to_be_hidden(timeout=15000)
            text = page.inner_text("#jNote")
            page.click("#jClose")
            return text

        page.fill("#team", "my team")
        text = told("switch", "팀 바꾸기")
        check("a wrong team name is explained with a name that works", "my-team" in text, text)
        text = told("domains-ls", "도메인 목록")
        check("a domain problem does not tell the user to overwrite a secret", "덮어쓰" not in text, text)
        page.fill("#envName", "API_KEY")
        page.fill("#envValue", "v")
        text = told("env-add", "환경변수 추가")
        check("an existing secret still points to the overwrite box", "덮어쓰기" in text, text)
        page.close()
    finally:
        k.close()

    # a removal that could not sign out does not claim plain success
    k = Kit(tab="remove", fail=True, home=True)
    try:
        d = k.root / "APPDATA" / "com.vercel.cli" / "Data"
        d.mkdir(parents=True)
        (d / "auth.json").write_text('{"token": "not-a-real-token"}')
        page = browser.new_page()
        page.goto(f"{k.base}/?k={k.token}")
        page.click("[data-run=uninstall]")
        try:
            expect(page.locator("#jNote")).to_contain_text("로그인 정보가 남아", timeout=20000)
            check("removal warns that the sign-in is still on this PC", "warn" in page.get_attribute("#jNote", "class"))
        except AssertionError:
            check("removal warns that the sign-in is still on this PC", False, page.inner_text("#jNote"))
        page.close()
    finally:
        k.close()
    browser.close()

print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
sys.exit(1 if FAIL else 0)
