"""Render the real dashboard.html with example data and save screenshots."""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(sys.argv[1])
OUT = ROOT / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)

PAGE = (ROOT / "lib" / "dashboard.html").read_text(encoding="utf-8")


def state(installed: bool, logged: bool, secrets: list[str]) -> dict:
    return {
        "node": {"found": True, "ok": True, "version": "v22.20.0", "needs": 22},
        "npm": True,
        "vercel": {"ok": installed, "old": False, "version": "69.10.0" if installed else ""},
        "loggedIn": logged,
        "folder": {
            "ok": True,
            "path": "C:\\Users\\example\\Documents\\my-site",
            "linked": False,
            "published": False,
            "project": "",
            "suggestedName": "my-site-k7md",
            "files": ["css/", "images/", "index.html", "package.json"],
            "more": False,
            "looksWeb": True,
            "envFile": False,
            "secrets": secrets,
        },
    }


def shoot(browser, name: str, tab: str, data: dict, click: str | None = None) -> None:
    ctx = browser.new_context(viewport={"width": 1100, "height": 760}, color_scheme="light", locale="ko-KR")
    ctx.add_init_script("sessionStorage.setItem('autoSetup','1')")
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    html = PAGE.replace("__KIT_TOKEN__", "example").replace("__KIT_NONCE__", "n").replace("__KIT_TAB__", tab)

    def handle(route):
        url = route.request.url
        if "/api/state" in url:
            body = json.dumps(data)
        elif "/api/log" in url:
            body = json.dumps({"running": False, "off": 0, "text": ""})
        elif "/api/" in url:
            body = "{}"
        else:
            return route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)
        return route.fulfill(status=200, content_type="application/json", body=body)

    page.route("http://kit.example/**", handle)
    page.goto("http://kit.example/")
    page.wait_for_function("document.getElementById('nextTitle').textContent !== '확인하는 중…'")
    if click:
        page.click(click)
        page.wait_for_selector("#confirmOv:not([hidden])")
        page.screenshot(path=str(OUT / name))
    else:
        page.screenshot(path=str(OUT / name), full_page=True)
    if errors:
        raise SystemExit(f"page errors in {name}: {errors}")
    print(name, (OUT / name).stat().st_size)
    ctx.close()


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    shoot(b, "dashboard-start.png", "home", state(True, True, []))
    shoot(b, "dashboard-install.png", "install", state(False, False, []))
    shoot(b, "dashboard-manage.png", "manage", state(True, True, []))
    shoot(b, "dashboard-secret-confirm.png", "home", state(True, True, [".env", "key.pem"]), click="#btnPreview")
    b.close()
