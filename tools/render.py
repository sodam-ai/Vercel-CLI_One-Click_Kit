"""Rebuild the four PDF manuals: pandoc -> HTML -> Edge print, drawing mermaid blocks first."""
import base64
import hashlib
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from urllib.parse import unquote

REPO = "https://github.com/sodam-ai/Vercel-CLI_One-Click_Kit/blob/main"

from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[1])
HERE = Path(__file__).parent
SHOTS = HERE / "shots"
SHOTS.mkdir(exist_ok=True)
# The one outside script this tool runs: an exact version, accepted only with this fingerprint.
MERMAID = "https://cdn.jsdelivr.net/npm/mermaid@11.17.2/dist/mermaid.min.js"
MERMAID_SHA256 = "581ed7d74bd9048d0e3a91363927d72ef22942d7722546b27f7cc29e35390eb8"


def mermaid_source() -> str:
    with urllib.request.urlopen(MERMAID, timeout=60) as res:
        data = res.read()
    if hashlib.sha256(data).hexdigest() != MERMAID_SHA256:
        raise SystemExit("mermaid download does not match the recorded fingerprint; nothing was run")
    return data.decode("utf-8")

CSS = """body{font-family:'Segoe UI','Malgun Gothic',sans-serif;font-size:10.5pt;line-height:1.6;color:#1f2328;margin:0}
h1{font-size:19pt;border-bottom:2px solid #d0d7de;padding-bottom:6px}
h2{font-size:14pt;border-bottom:1px solid #d0d7de;padding-bottom:4px;margin-top:22px;break-after:avoid}
table{border-collapse:collapse;width:100%;margin:8px 0}th,td{border:1px solid #d0d7de;padding:4px 8px;vertical-align:top}
th{background:#f6f8fa}tr{break-inside:avoid}
code{font-family:Consolas,'Malgun Gothic',monospace;background:#f3f4f6;padding:1px 4px;border-radius:3px}
pre{background:#f6f8fa;padding:10px;border-radius:6px;white-space:pre-wrap;break-inside:avoid}pre code{background:none;padding:0}
blockquote{margin:8px 0;padding:2px 12px;border-left:4px solid #d0d7de;color:#57606a}
hr{border:0;border-top:1px solid #d8dee4;margin:16px 0}a{color:#0969da;text-decoration:none}"""

EXTRA = "img{max-width:100%;height:auto;border:1px solid #d0d7de}.mermaid{break-inside:avoid;text-align:center}.mermaid svg{max-width:100%;max-height:235mm;height:auto}summary{font-weight:600}"
failed = False

script = mermaid_source()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    for name in ("README", "README.en", "왕초보가이드", "GUIDE.en"):
        body = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", str(ROOT / f"{name}.md")],
                              capture_output=True, check=True).stdout.decode("utf-8")
        body, count = re.subn(r'<pre class="mermaid"><code>(.*?)</code></pre>',
                              lambda m: f'<div class="mermaid">{m.group(1)}</div>', body, flags=re.S)
        body = body.replace("<details>", "<details open>")
        # A PDF keeps every link it is printed with, so nothing may resolve to a folder on this PC:
        # pictures are embedded and links to other files point at the repository instead.
        body = re.sub(r'(<img\b[^>]*?\bsrc=")(?!data:|https?:)([^"]+)"',
                      lambda m: m.group(1) + "data:image/png;base64,"
                      + base64.b64encode((ROOT / unquote(m.group(2))).read_bytes()).decode() + '"', body)
        body = re.sub(r'href="(?!#|https?:|mailto:)([^"]+)"', lambda m: f'href="{REPO}/{m.group(1)}"', body)
        doc = f"<!doctype html><meta charset='utf-8'><title>{name}</title><style>{CSS}{EXTRA}</style>{body}"
        src = HERE / f"{name}.render.html"
        src.write_text(doc, encoding="utf-8")
        page = browser.new_page(viewport={"width": 794, "height": 1100})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        # the page needs nothing from the internet; pictures are already inside it
        page.route(re.compile(r"^(https?|wss?):"), lambda route: route.abort())
        page.goto(src.as_uri(), wait_until="load")
        if count:
            page.add_script_tag(content=script)
            results = page.evaluate("""async () => {
                mermaid.initialize({startOnLoad:false, theme:'default'});
                const out = [];
                const nodes = [...document.querySelectorAll('div.mermaid')];
                for (let i = 0; i < nodes.length; i++) {
                    const code = nodes[i].textContent;
                    try {
                        await mermaid.parse(code);
                        const r = await mermaid.render('m' + i, code);
                        nodes[i].innerHTML = r.svg;
                        out.push('ok');
                    } catch (e) { out.push(String(e.message || e)); }
                }
                return out;
            }""")
            print(name, "diagrams:", results, "version", page.evaluate("mermaid.version || ''"))
            failed |= any(r != "ok" for r in results)
            for i, node in enumerate(page.query_selector_all("div.mermaid")):
                node.screenshot(path=str(SHOTS / f"{name}-diagram{i + 1}.png"))
        broken = page.evaluate("[...document.images].filter(i => !i.complete || !i.naturalWidth).map(i => i.src)")
        if broken or errors:
            print(name, "broken images:", broken, "errors:", errors)
            failed = True
        tmp = ROOT / f"{name}.pdf.tmp"
        page.pdf(path=str(tmp), format="A4", print_background=True,
                 margin={"top": "15mm", "bottom": "15mm", "left": "14mm", "right": "14mm"})
        os.replace(tmp, ROOT / f"{name}.pdf")
        print(name, (ROOT / f"{name}.pdf").stat().st_size, "bytes", "images", page.evaluate("document.images.length"))
        page.close()
        src.unlink()
    browser.close()

sys.exit(1 if failed else 0)
