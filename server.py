#!/usr/bin/env python3
"""Oxalis Site Service — local content editor + publisher for oxalisinhouse.com.

Run: .venv/bin/python server.py  (port 5080)
"""
import subprocess
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, send_from_directory, url_for

import build as builder

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"

app = Flask(__name__)


def pages():
    return sorted(CONTENT.glob("*.md"))


@app.route("/")
def index():
    plist = [{"name": p.stem, "size": p.stat().st_size} for p in pages()]
    return render_template("index.html", pages=plist)


@app.route("/edit/<name>")
def edit(name):
    p = safe_path(name)
    return render_template("edit.html", page=p.stem, text=p.read_text())


@app.route("/save/<name>", methods=["POST"])
def save(name):
    p = safe_path(name)
    p.write_text(request.form["text"])
    return redirect(url_for("preview", name=p.stem))


@app.route("/preview/<name>")
def preview(name):
    subprocess.run([".venv/bin/python", "build.py"], cwd=ROOT, check=True,
                   capture_output=True)
    stem = Path(name).stem
    fname = "index.html" if stem == "index" else f"{stem}.html"
    return send_from_directory(ROOT / "site", fname)


@app.route("/new", methods=["POST"])
def new():
    name = request.form["name"].strip().lower()
    if not name or not name.replace("-", "").isalnum():
        return "bad name", 400
    p = CONTENT / f"{name}.md"
    if not p.exists():
        p.write_text(f"---\ntitle: {name.replace('-', ' ').title()}\n---\n\n# {name.title()}\n\nWrite here.\n")
    return redirect(url_for("edit", name=p.stem))


@app.route("/publish", methods=["POST"])
def publish():
    r = subprocess.run([".venv/bin/python", "build.py"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        return render_template("result.html", ok=False, log=r.stdout + r.stderr)
    g = subprocess.run(["git", "add", "-A"], cwd=ROOT, capture_output=True, text=True)
    c = subprocess.run(["git", "commit", "-m", f"content update {__import__('datetime').datetime.now():%Y-%m-%d %H:%M}"],
                       cwd=ROOT, capture_output=True, text=True)
    push = subprocess.run(["git", "push"], cwd=ROOT, capture_output=True, text=True)
    log = r.stdout + c.stdout + c.stderr + push.stdout + push.stderr
    ok = push.returncode == 0
    return render_template("result.html", ok=ok, log=log)


def safe_path(name: str) -> Path:
    name = Path(name).stem
    p = CONTENT / f"{name}.md"
    if not p.exists():
        abort(404)
    return p


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5080, debug=False)