# Oxalis In House — oxalisinhouse.com

Static site grown from Markdown, built on oxalis (the AI workstation in the house).

## Layout
- `content/*.md` — the actual content (Markdown, optional `---` frontmatter with `title:` / `description:`)
- `build.py` — renders `content/` → `site/` (static HTML + CSS, copies `static/` assets)
- `server.py` — local content service (Flask, port 5080): edit pages in-browser, preview, and **Publish** = build + git commit + push
- `site/` — build output (gitignored locally; Cloudflare Pages builds from source or serves this)

## Run the content service
```bash
cd ~/workspace/oxalisinhouse
.venv/bin/python server.py        # http://oxalis.local:5080
```

## Publish
Click **⬆ Build & Publish** in the service, or:
```bash
.venv/bin/python build.py && git add -A && git commit -m "update" && git push
```

## Deploy target
Cloudflare Pages (TBD — repo + DNS setup pending).