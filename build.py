#!/usr/bin/env python3
"""Build oxalisinhouse.com: render content/*.md -> site/*.html"""
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"

BASE_CSS = """
:root { --bg:#0f1115; --fg:#e8e6e1; --muted:#9aa0a6; --accent:#7ee0a3; --card:#181b21; }
* { box-sizing: border-box; }
body { margin:0; font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif;
       background:var(--bg); color:var(--fg); line-height:1.6; }
main { max-width: 42rem; margin: 0 auto; padding: 3rem 1.25rem 4rem; }
header.site { border-bottom:1px solid #262a31; }
header.site div { max-width:42rem; margin:0 auto; padding:1rem 1.25rem; display:flex; gap:1rem; align-items:baseline; }
header.site .brand { font-weight:700; letter-spacing:.02em; color:var(--accent); text-decoration:none; }
header.site nav a { color:var(--muted); text-decoration:none; margin-left:1rem; font-size:.95rem; }
header.site nav a:hover { color:var(--fg); }
h1,h2,h3 { line-height:1.25; }
h1 { font-size:2rem; }
a { color:var(--accent); }
code { background:var(--card); padding:.1em .35em; border-radius:4px; font-size:.9em; }
footer { color:var(--muted); font-size:.85rem; text-align:center; padding:2rem 1rem; border-top:1px solid #262a31; }
"""

PAGE_TMPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<header class="site"><div>
  <a class="brand" href="/">Oxalis In House</a>
  <nav><a href="/">Home</a></nav>
</div></header>
<main>
{body}
</main>
<footer>&copy; Oxalis In House &mdash; grown with love at Aunt AnnE's place.</footer>
</body>
</html>
"""


def parse_frontmatter(text: str):
    """Split optional --- yaml-ish frontmatter from markdown body."""
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip("'\"")
        text = text[m.end():]
    return meta, text


def build():
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()

    md = markdown.Markdown(extensions=["meta", "toc"])
    pages = sorted(CONTENT.glob("*.md"))
    if not pages:
        raise SystemExit("no markdown files in content/")

    for src in pages:
        md.reset()
        meta, body = parse_frontmatter(src.read_text())
        html_body = md.convert(body)
        title = meta.get("title") or (md.Meta.get("title", ["Oxalis In House"])[0] if md.Meta else "Oxalis In House")
        desc = meta.get("description") or (md.Meta.get("description", [""])[0] if md.Meta else "")
        out = SITE / ( "index.html" if src.stem == "index" else f"{src.stem}.html")
        out.write_text(PAGE_TMPL.format(title=title, description=desc, body=html_body))
        print(f"built {out.relative_to(ROOT)}")

    (SITE / "style.css").write_text(BASE_CSS)
    static = ROOT / "static"
    if static.exists():
        for item in static.iterdir():
            dst = SITE / item.name
            if item.is_dir():
                shutil.copytree(item, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(item, dst)
        print("copied static/ assets")


if __name__ == "__main__":
    build()