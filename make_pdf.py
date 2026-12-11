#!/usr/bin/env python3
"""Render each research entry that has `pdf:` set into files/<pdf> with pandoc + pdflatex.

Run locally (`make pdf`) and commit the PDF; CI does not have LaTeX.
"""
import datetime
import subprocess
import tempfile
from pathlib import Path

import yaml

from build import ROOT, items

cfg = yaml.safe_load((ROOT / "site.yml").read_text())
for meta, body in items("research"):
    if not meta.get("pdf") or str(meta["pdf"]).startswith("http"):
        continue
    url = f'{cfg["site_url"].rstrip("/")}/research/{meta["_slug"]}/'
    d = meta.get("updated") or meta.get("date") or datetime.date.today()
    head = {
        "title": meta["title"],
        "author": f'{cfg["name"]}, {cfg["affiliation"]}',
        "date": f'{meta.get("type", "Working paper")}, {d:%-d %B %Y}. Latest version: {url}',
        "abstract": meta.get("abstract", ""),
        "keywords": meta.get("keywords", []),
        "geometry": "margin=1in",
        "fontsize": "11pt",
        "linkcolor": "blue",
        "urlcolor": "blue",
        "colorlinks": True,
    }
    extra = ""
    if meta.get("keywords") or meta.get("jel"):
        extra = f'\n\n**Keywords:** {"; ".join(meta.get("keywords", []))}. **JEL:** {", ".join(meta.get("jel", []))}.\n'
    src = "---\n" + yaml.safe_dump(head, allow_unicode=True) + "---\n" + extra + "\n" + body
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(src)
    out = ROOT / "files" / meta["pdf"]
    subprocess.run(["pandoc", f.name, "-o", str(out), "--pdf-engine=pdflatex"], check=True)
    Path(f.name).unlink()
    print("wrote", out.relative_to(ROOT))
