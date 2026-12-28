"""Static checks for the four manuals. Exit code 1 when anything fails."""
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(sys.argv[1])
NAMES = ["README.md", "README.en.md", "왕초보가이드.md", "GUIDE.en.md"]
problems: list[str] = []


def slug(title: str) -> str:
    text = re.sub(r"[*`]", "", title.strip().lower())
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def strip_fences(md: str) -> str:
    return re.sub(r"^```.*?^```[ \t]*$", "", md, flags=re.M | re.S)


def fences(md: str, lang: str) -> list[str]:
    return re.findall(rf"^```{lang}\n(.*?)^```", md, flags=re.M | re.S)


def mermaid_shape(block: str) -> str:
    """Drop every visible label so only ids, arrows and order remain."""
    out = []
    for line in block.splitlines():
        s = line.strip()
        s = re.sub(r'"[^"]*"', '"L"', s)
        if s.startswith("participant"):
            s = s.split(" as ")[0]
        s = re.sub(r"^((?:opt|alt|loop|else)\b).*", r"\1", s)
        s = re.sub(r"^(\w+-{1,2}>>\w+):.*", r"\1", s)
        out.append(s)
    return "\n".join(out)


docs = {n: (ROOT / n).read_text(encoding="utf-8").replace("\r\n", "\n") for n in NAMES}
urls: set[str] = set()

for name, md in docs.items():
    body = strip_fences(md)
    anchors = {slug(h) for h in re.findall(r"^#{1,6}\s+(.+)$", body, flags=re.M)}
    links = re.findall(r"!?\[[^\]]*\]\(([^)\s]+)\)", body)
    for link in links:
        if link.startswith("#"):
            if link[1:] not in anchors:
                problems.append(f"{name}: broken anchor {link}")
        elif link.startswith("http"):
            urls.add(link)
        else:
            if not (ROOT / link).exists():
                problems.append(f"{name}: missing file {link}")
            if link.lower().endswith((".html", ".htm")):
                problems.append(f"{name}: link to HTML {link}")
    urls.update(re.findall(r"<(https?://[^>\s]+)>", body))
    if re.search(r"\.html?\b(?!`)", " ".join(links)):
        problems.append(f"{name}: html link")
    if body.count("<details>") != body.count("</details>"):
        problems.append(f"{name}: unbalanced details")
    for pat, label in [
        (r"C:\\Users\\(?!example|yourname|이름|내이름)\w+", "real user path"),
        (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.(?:com|net|org|kr|io)\b", "email"),
        (r"gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY", "secret"),
    ]:
        if re.search(pat, md):
            problems.append(f"{name}: {label}")
    print(f"{name}: {len(anchors)} headings, {len(links)} links, {md.count('<details>')} toggles, "
          f"{len(fences(md, 'mermaid'))} diagrams")


def outline(md: str) -> dict:
    body = strip_fences(md)
    return {
        "heading levels": [len(m) for m in re.findall(r"^(#{1,6})\s", body, flags=re.M)],
        "section numbers": re.findall(r"^#{2,3}\s+(\d+(?:-\d+)?)\.", body, flags=re.M),
        "table rows per table": [len(t.strip().splitlines()) for t in re.findall(r"(?:^\|.*\n)+", body, flags=re.M)],
        "images": re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body),
        "toggles": body.count("<details>"),
        "list items": len(re.findall(r"^\s*(?:-|\d+\.)\s", body, flags=re.M)),
        "powershell": fences(md, "powershell"),
        "mermaid shape": [mermaid_shape(b) for b in fences(md, "mermaid")],
    }


for ko, en in [("README.md", "README.en.md"), ("왕초보가이드.md", "GUIDE.en.md")]:
    a, b = outline(docs[ko]), outline(docs[en])
    for key in a:
        same = a[key] == b[key]
        print(f"parity {ko} / {en}: {key}: {'same' if same else 'DIFFERENT'}")
        if not same:
            problems.append(f"parity {ko}/{en}: {key}: {a[key]} != {b[key]}")

for url in sorted(urls):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (link-check)"})
    try:
        with urllib.request.urlopen(req, timeout=25) as res:
            code = res.status
    except Exception as exc:  # report, do not hide
        code = getattr(exc, "code", str(exc)[:80])
    print(f"url {code} {url}")
    if code != 200:
        problems.append(f"url {code} {url}")

print("\nPROBLEMS:" if problems else "\nno problems")
for p in problems:
    print(" -", p)
sys.exit(1 if problems else 0)
