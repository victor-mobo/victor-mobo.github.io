#!/usr/bin/env python3
"""Build the site into _site/.

Everything you edit lives in content/ and files/:
  site.yml                 name, affiliation, links, profile used in structured data
  content/home.md          home page text
  content/research/*.md    one file per paper (front matter + full text or abstract)
  content/teaching/*.md    one file per course
  files/*                  PDFs, slides, CV (copied to /files/)
Files whose name starts with "_" are ignored.

Besides the HTML pages, the build writes what search engines and LLM crawlers read:
  /<page>.md               plain-markdown copy of every page
  /llms.txt, /llms-full.txt   site index and full text for language models (llmstxt.org)
  /sitemap.xml, /robots.txt
  JSON-LD (schema.org Person, ScholarlyArticle, FAQPage) and Google Scholar citation_* tags.
"""
import datetime
import html
import json
import re
import shutil
from pathlib import Path

import markdown
import yaml

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
MD = markdown.Markdown(extensions=["extra", "smarty"])

SECTIONS = [  # (slug, label)
    ("index", "Home"),
    ("research", "Research"),
    ("teaching", "Teaching"),
    ("cv", "CV"),
    ("contact", "Contact"),
]
STATUS_ORDER = [
    ("publication", "Publications"),
    ("working-paper", "Working papers"),
    ("work-in-progress", "Work in progress"),
]
MATH = re.compile(r"(\$\$.+?\$\$|(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$)", re.S)


# ---------- reading ----------

def split(path):
    """Return (front-matter dict, markdown body)."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if m:
        return yaml.safe_load(m.group(1)) or {}, m.group(2)
    return {}, text


def md(text):
    """Markdown to HTML, leaving $...$ and $$...$$ untouched for KaTeX."""
    stash = []

    def hold(m):
        stash.append(m.group(0))
        return f"\x00{len(stash) - 1}\x00"

    MD.reset()
    out = MD.convert(MATH.sub(hold, text))
    out = re.sub(r"\x00(\d+)\x00", lambda m: html.escape(stash[int(m.group(1))], quote=False), out)
    return out.replace("\\$", '<span class="usd">$</span>')  # escaped dollar: currency, not math


def items(folder):
    out = []
    for p in sorted((ROOT / "content" / folder).glob("*.md")):
        if p.name.startswith("_"):
            continue
        meta, body = split(p)
        if meta.get("draft"):
            continue
        meta["_slug"] = p.stem
        out.append((meta, body))
    return out


def e(s):
    return html.escape(str(s))


def fmt_date(d):
    return d.strftime("%-d %B %Y") if isinstance(d, datetime.date) else str(d)


def short(s, n=300):
    """First sentences of s up to about n characters, for meta descriptions."""
    s = plain(s)
    if len(s) <= n:
        return s
    cut = s.rfind(". ", 0, n)
    return s[: cut + 1] if cut > 80 else s[:n].rsplit(" ", 1)[0] + "…"


def plain(s):
    """Strip markdown/HTML for meta descriptions."""
    s = re.sub(r"<[^>]+>|[*_`#>\[\]]", "", str(s))
    return re.sub(r"\s+", " ", s).strip()


# ---------- page shell ----------

def person(cfg):
    p = {
        "@type": "Person",
        "@id": cfg["site_url"] + "/#person",
        "name": cfg["name"],
        "url": cfg["site_url"] + "/",
        "jobTitle": cfg.get("position"),
        "description": cfg.get("description"),
        "affiliation": {"@type": "CollegeOrUniversity", "name": cfg.get("affiliation")},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": n} for n in cfg.get("alumni_of", [])],
        "knowsAbout": cfg.get("knows_about", []),
        "sameAs": list((cfg.get("links") or {}).values()),
    }
    if cfg.get("given_name"):
        p["givenName"], p["familyName"] = cfg["given_name"], cfg["family_name"]
    return {k: v for k, v in p.items() if v}


def page(cfg, path, title, body, description, *, jsonld=(), head="", math=False):
    """path is the URL path ('/', '/research/', '/research/x/')."""
    slug = path.strip("/").split("/")[0] or "index"
    nav = "".join(
        f'<a href="{"/" if s == "index" else f"/{s}/"}"{" class=on" if s == slug else ""}>{l}</a>'
        for s, l in SECTIONS
    )
    t = f'{cfg["name"]} · {cfg["position"]}, {cfg["affiliation"]}' if path == "/" else f'{title} · {cfg["name"]}'
    url = cfg["site_url"] + path
    ld = [{"@context": "https://schema.org", **person(cfg)}] + [{"@context": "https://schema.org", **j} for j in jsonld]
    ld_html = "".join(
        f'<script type="application/ld+json">{json.dumps(j, ensure_ascii=False)}</script>\n' for j in ld
    )
    katex = (
        '<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">\n'
        '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>\n'
        '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" '
        "onload=\"renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},"
        "{left:'$',right:'$',display:false}]})\"></script>\n"
        if math else ""
    )
    md_href = "/index.md" if path == "/" else path.rstrip("/") + ".md"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(description)}">
<meta name="author" content="{e(cfg["name"])}">
<link rel="canonical" href="{e(url)}">
<link rel="alternate" type="text/markdown" href="{e(md_href)}" title="Markdown version">
<meta property="og:type" content="{"article" if path.count("/") > 2 else "profile"}">
<meta property="og:site_name" content="{e(cfg["name"])}">
<meta property="og:title" content="{e(title if path != "/" else cfg["name"])}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{e(url)}">
<meta name="twitter:card" content="summary">
{head}{ld_html}{katex}<link rel="stylesheet" href="/assets/style.css"></head>
<body><div class="wrap">
<header><a class="name" href="/">{e(cfg["name"])}</a><nav>{nav}</nav></header>
<main>{body}</main>
<footer>Last updated {e(cfg["_built"])} · <a href="{e(md_href)}">Markdown</a> · <a href="/llms.txt">llms.txt</a></footer>
</div></body></html>"""


class Site:
    """Collects every page so the markdown mirrors, llms.txt and sitemap stay in sync."""

    def __init__(self, cfg):
        self.cfg, self.pages = cfg, []  # (path, title, description, markdown)

    def write(self, path, title, description, html_text, md_text):
        d = OUT / path.strip("/")
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html_text, encoding="utf-8")
        mdp = OUT / "index.md" if path == "/" else OUT / (path.strip("/") + ".md")
        mdp.write_text(md_text.strip() + "\n", encoding="utf-8")
        self.pages.append((path, title, description, md_text))


# ---------- research ----------

def links(meta, slug=None):
    parts = []
    for key, label in [("pdf", "PDF"), ("slides", "Slides"), ("code", "Code"), ("data", "Data")]:
        v = meta.get(key)
        if v:
            href = v if str(v).startswith("http") else f"/files/{v}"
            parts.append(f'<a href="{e(href)}">{label}</a>')
    if meta.get("url"):
        parts.append(f'<a href="{e(meta["url"])}">Journal / SSRN</a>')
    if slug:
        parts.append(f'<a href="/research/{e(slug)}.md">Markdown</a>')
    return " · ".join(parts)


def abstract_of(meta, body):
    """Front-matter abstract if given; otherwise the body is the abstract."""
    return meta.get("abstract") or body


def authors(meta, cfg):
    co = meta.get("coauthors")
    return [cfg["name"]] + ([c.strip() for c in co.split(",")] if co else [])


def bibtex(meta, cfg, url):
    key = re.sub(r"\W", "", cfg.get("family_name", cfg["name"]).split("-")[0].lower()) + str(meta.get("year", ""))
    key += re.sub(r"\W", "", meta.get("short_title", meta["title"]).split()[0].lower())
    fields = [
        ("author", " and ".join(authors(meta, cfg))),
        ("title", meta["title"]),
        ("year", meta.get("year", "")),
        ("note", f'{meta.get("type", "Working paper")}, {cfg["affiliation"]}'),
        ("url", url),
    ]
    return "@misc{" + key + ",\n" + ",\n".join(f"  {k} = {{{v}}}" for k, v in fields) + "\n}"


def paper_list_item(meta, body):
    slug = meta["_slug"]
    co = f'<div class="co">with {e(meta["coauthors"])}</div>' if meta.get("coauthors") else ""
    sub = " · ".join(e(x) for x in (meta.get("type"), meta.get("venue")) if x)
    venue = f'<div class="venue">{sub}</div>' if sub else ""
    return (
        f'<article class="item"><h3><a href="/research/{e(slug)}/">{e(meta.get("title", "Untitled"))}</a></h3>'
        f'{co}{venue}<div class="abstract">{md(abstract_of(meta, body))}</div>'
        f'<div class="links">{links(meta, slug)}</div></article>'
    )


def paper_page(site, meta, body):
    cfg = site.cfg
    slug, path = meta["_slug"], f'/research/{meta["_slug"]}/'
    url = cfg["site_url"] + path
    abstract = abstract_of(meta, body)
    full = meta.get("abstract") and body.strip()
    kw, jel = meta.get("keywords", []), meta.get("jel", [])
    pdf_url = f'{cfg["site_url"]}/files/{meta["pdf"]}' if meta.get("pdf") and not str(meta["pdf"]).startswith("http") else meta.get("pdf")
    date, updated = meta.get("date"), meta.get("updated") or meta.get("date")
    dates = []
    if date:
        dates.append(f"First posted {fmt_date(date)}")
    if updated and updated != date:
        dates.append(f"updated {fmt_date(updated)}")

    # Google Scholar / Highwire tags
    head = f'<meta name="citation_title" content="{e(meta["title"])}">\n'
    head += "".join(f'<meta name="citation_author" content="{e(a)}">\n' for a in authors(meta, cfg))
    if date:
        head += f'<meta name="citation_publication_date" content="{date:%Y/%m/%d}">\n'
    head += f'<meta name="citation_abstract_html_url" content="{e(url)}">\n'
    if pdf_url:
        head += f'<meta name="citation_pdf_url" content="{e(pdf_url)}">\n'
    head += f'<meta name="citation_technical_report_institution" content="{e(cfg["affiliation"])}">\n'
    if kw:
        head += f'<meta name="keywords" content="{e(", ".join(kw))}">\n'

    article = {
        "@type": "ScholarlyArticle",
        "@id": url + "#article",
        "headline": meta.get("short_title", meta["title"]),
        "name": meta["title"],
        "author": [{"@id": cfg["site_url"] + "/#person"}] + [{"@type": "Person", "name": a} for a in authors(meta, cfg)[1:]],
        "abstract": plain(abstract),
        "keywords": kw + [f"JEL {j}" for j in jel],
        "genre": meta.get("type", "Working paper"),
        "creativeWorkStatus": {"work-in-progress": "Draft", "working-paper": "Draft", "publication": "Published"}.get(meta.get("status"), "Draft"),
        "inLanguage": "en",
        "url": url,
        "isAccessibleForFree": True,
        "sourceOrganization": {"@type": "CollegeOrUniversity", "name": cfg["affiliation"]},
    }
    if date:
        article["datePublished"] = str(date)
        article["dateModified"] = str(updated)
    if pdf_url:
        article["encoding"] = {"@type": "MediaObject", "contentUrl": pdf_url, "encodingFormat": "application/pdf"}
    jsonld = [{k: v for k, v in article.items() if v}]
    faq = meta.get("faq") or []
    if faq:
        jsonld.append({
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": plain(f["a"])}} for f in faq],
        })

    co = f' with {e(meta["coauthors"])}' if meta.get("coauthors") else ""
    kw_html = ""
    if kw:
        kw_html += f'<p class="kw"><strong>Keywords:</strong> {e("; ".join(kw))}</p>'
    if jel:
        kw_html += f'<p class="kw"><strong>JEL codes:</strong> {e(", ".join(jel))}</p>'
    faq_html = "".join(f'<h3>{e(f["q"])}</h3>{md(f["a"])}' for f in faq)
    bib = bibtex(meta, cfg, url)
    cite = f'{"; ".join(authors(meta, cfg))} ({meta.get("year", "")}). “{meta["title"]}.” {meta.get("type", "Working paper")}, {cfg["affiliation"]}. {url}'
    html_body = (
        f'<article class="paper"><h1>{e(meta["title"])}</h1>'
        f'<p class="byline"><a href="/">{e(cfg["name"])}</a>{co} · {e(cfg["affiliation"])}<br>'
        f'{e(meta.get("type", ""))}{" · " if meta.get("type") and dates else ""}{e(", ".join(dates))}</p>'
        f'<div class="links">{links(meta, slug)}</div>'
        f'<section class="abstract"><h2>Abstract</h2>{md(abstract)}</section>{kw_html}'
        + (md(body) if full else "")
        + (f'<section class="faq"><h2>Frequently asked questions</h2>{faq_html}</section>' if faq else "")
        + f'<section class="cite"><h2>How to cite</h2><p>{e(cite)}</p><pre>{e(bib)}</pre></section></article>'
    )

    md_text = f'# {meta["title"]}\n\n'
    md_text += f'**Author:** {", ".join(authors(meta, cfg))} ({cfg["affiliation"]})  \n'
    md_text += f'**Type:** {meta.get("type", "Working paper")}  \n'
    if dates:
        md_text += f'**Dates:** {", ".join(dates)}  \n'
    md_text += f"**URL:** {url}  \n"
    if pdf_url:
        md_text += f"**PDF:** {pdf_url}  \n"
    if kw:
        md_text += f'**Keywords:** {"; ".join(kw)}  \n'
    if jel:
        md_text += f'**JEL:** {", ".join(jel)}  \n'
    md_text += f"\n## Abstract\n\n{plain(abstract)}\n\n"
    if full:
        md_text += body.strip() + "\n\n"
    if faq:
        md_text += "## Frequently asked questions\n\n" + "".join(f'### {f["q"]}\n\n{plain(f["a"])}\n\n' for f in faq)
    md_text += f"## How to cite\n\n{cite}\n\n```bibtex\n{bib}\n```\n"

    title = meta.get("short_title", meta["title"])
    site.write(path, meta["title"], short(abstract), page(
        cfg, path, title, html_body, short(abstract), jsonld=jsonld, head=head, math="$" in body), md_text)


# ---------- crawler files ----------

def llms_txt(site):
    cfg = site.cfg
    lines = [f'# {cfg["name"]}', "", f'> {cfg["description"]}', ""]
    lines += [cfg.get("bio", "").strip(), ""]
    groups = [("Pages", lambda p: p.count("/") <= 2), ("Research", lambda p: p.startswith("/research/") and p.count("/") > 2)]
    for label, keep in groups:
        lines.append(f"## {label}\n")
        for path, title, desc, _ in site.pages:
            if keep(path):
                mdp = "/index.md" if path == "/" else path.rstrip("/") + ".md"
                lines.append(f'- [{title}]({cfg["site_url"]}{mdp}): {desc}')
        lines.append("")
    lines += ["## Optional\n", f'- [Full text of this site]({cfg["site_url"]}/llms-full.txt)',
              f'- [CV (PDF)]({cfg["site_url"]}/files/{cfg.get("cv_file", "cv.pdf")})']
    lines += [f"- [{l}]({u})" for l, u in (cfg.get("links") or {}).items()]
    (OUT / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    full = [f'# {cfg["name"]}: full site text\n\nSource: {cfg["site_url"]}/ (built {cfg["_built"]})\n']
    for path, _, _, text in site.pages:
        full.append(f'\n---\n\nURL: {cfg["site_url"]}{path}\n\n{text.strip()}\n')
    (OUT / "llms-full.txt").write_text("".join(full), encoding="utf-8")


def sitemap_and_robots(site):
    cfg = site.cfg
    today = datetime.date.today().isoformat()
    urls = "".join(f'<url><loc>{cfg["site_url"]}{p}</loc><lastmod>{today}</lastmod></url>' for p, *_ in site.pages)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Googlebot", "Bingbot", "Applebot",
            "Applebot-Extended", "CCBot", "DuckAssistBot", "meta-externalagent", "cohere-ai"]
    robots = "".join(f"User-agent: {b}\nAllow: /\n\n" for b in bots)
    robots += f'User-agent: *\nAllow: /\n\nSitemap: {cfg["site_url"]}/sitemap.xml\n'
    (OUT / "robots.txt").write_text(robots)


# ---------- build ----------

def build():
    cfg = yaml.safe_load((ROOT / "site.yml").read_text())
    cfg["site_url"] = cfg["site_url"].rstrip("/")
    cfg["_built"] = datetime.date.today().strftime("%-d %B %Y")
    site = Site(cfg)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    shutil.copytree(ROOT / "files", OUT / "files", ignore=shutil.ignore_patterns(".gitkeep"))
    (OUT / ".nojekyll").touch()

    papers = items("research")
    group_of = lambda m: m.get("status", "working-paper")

    # Home
    _, home_md = split(ROOT / "content" / "home.md")
    photo = cfg.get("photo")
    img = f'<img class="photo" src="/files/{e(photo)}" alt="{e(cfg["name"])}">' if photo and (ROOT / "files" / photo).exists() else ""
    side = f'<aside>{img}<p>{e(cfg.get("position", ""))}<br>{e(cfg.get("affiliation", ""))}</p>{ext_links(cfg)}</aside>'
    current = "".join(
        f'<li><a href="/research/{e(m["_slug"])}/">{e(m["title"])}</a> ({e(m.get("type", "working paper")).lower()})</li>'
        for m, _ in papers)
    home = md(home_md) + (f"<h2>Current research</h2><ul>{current}</ul>" if current else "")
    home_md_full = home_md.strip() + "\n\n## Current research\n\n" + "".join(
        f'- [{m["title"]}]({cfg["site_url"]}/research/{m["_slug"]}/): {plain(abstract_of(m, b))}\n' for m, b in papers)
    site.write("/", cfg["name"], cfg["description"],
               page(cfg, "/", "Home", f'<div class="home"><div>{home}</div>{side}</div>', cfg["description"]),
               home_md_full)

    # Research list and one page per paper
    body, body_md = "<h1>Research</h1>", "# Research\n\n"
    if cfg.get("research_interests"):
        body += f'<p class="lede">{e(cfg["research_interests"])}</p>'
        body_md += f'Research interests: {cfg["research_interests"]}\n\n'
    for status, label in STATUS_ORDER:
        group = sorted((p for p in papers if group_of(p[0]) == status), key=lambda p: -int(p[0].get("year", 0)))
        if group:
            body += f"<h2>{label}</h2>" + "".join(paper_list_item(m, b) for m, b in group)
            body_md += f"## {label}\n\n" + "".join(
                f'### [{m["title"]}]({cfg["site_url"]}/research/{m["_slug"]}/)\n\n{plain(abstract_of(m, b))}\n\n' for m, b in group)
    if not papers:
        body += "<p>Papers will appear here.</p>"
    desc = f'Research by {cfg["name"]}: {cfg.get("research_interests", "")}'
    site.write("/research/", "Research", desc, page(cfg, "/research/", "Research", body, desc), body_md)
    for m, b in papers:
        paper_page(site, m, b)

    # Teaching
    courses = sorted(items("teaching"), key=lambda c: -int(c[0].get("year", 0)))
    body, body_md = "<h1>Teaching</h1>", "# Teaching\n\n"
    for m, b in courses:
        sub = " · ".join(str(m[k]) for k in ("role", "institution", "term") if m.get(k))
        body += f'<article class="item"><h3>{e(m.get("title", ""))}</h3><div class="venue">{e(sub)}</div>{md(b)}<div class="links">{links(m)}</div></article>'
        body_md += f'## {m.get("title", "")}\n\n{sub}\n\n{b.strip()}\n\n'
    if not courses:
        body += "<p>Teaching information will appear here.</p>"
        body_md += "No teaching listed yet.\n"
    desc = f'Teaching by {cfg["name"]}, {cfg["affiliation"]}.'
    site.write("/teaching/", "Teaching", desc, page(cfg, "/teaching/", "Teaching", body, desc), body_md)

    # CV
    cv = cfg.get("cv_file", "cv.pdf")
    desc = f'Curriculum vitae of {cfg["name"]}, {cfg["position"]}, {cfg["affiliation"]}.'
    if (ROOT / "files" / cv).exists():
        body = (f'<h1>CV</h1><p><a href="/files/{e(cv)}">Download CV (PDF)</a></p>'
                f'<object class="cv" data="/files/{e(cv)}" type="application/pdf"></object>')
    else:
        body = f"<h1>CV</h1><p>Add your CV as <code>files/{e(cv)}</code>.</p>"
    site.write("/cv/", "CV", desc, page(cfg, "/cv/", "CV", body, desc),
               f'# CV\n\n{cfg.get("bio", "").strip()}\n\nFull CV (PDF): {cfg["site_url"]}/files/{cv}\n')

    # Contact
    _, contact = split(ROOT / "content" / "contact.md")
    body = f"<h1>Contact</h1>{md(contact)}"
    contact_md = f"# Contact\n\n{contact.strip()}\n"
    if cfg.get("email"):
        body += f'<p>Email: <a href="mailto:{e(cfg["email"])}">{e(cfg["email"])}</a></p>'
        contact_md += f'\nEmail: {cfg["email"]}\n'
    desc = f'How to contact {cfg["name"]}, {cfg["affiliation"]}.'
    site.write("/contact/", "Contact", desc, page(cfg, "/contact/", "Contact", body, desc), contact_md)

    llms_txt(site)
    sitemap_and_robots(site)
    print(f"Built {len(papers)} papers, {len(courses)} courses, {len(site.pages)} pages -> {OUT}")


def ext_links(cfg):
    out = [f'<a href="{e(u)}">{e(l)}</a>' for l, u in (cfg.get("links") or {}).items()]
    return '<p class="ext">' + " · ".join(out) + "</p>" if out else ""


if __name__ == "__main__":
    build()
