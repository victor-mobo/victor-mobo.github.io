# victor-mobo.github.io

Personal site, built by `build.py` and deployed by GitHub Actions on every push to `main`.

## Updating the site
| To add | Do this |
|---|---|
| Paper | Copy `content/research/_example.md` to `content/research/<name>.md`, edit, drop the PDF in `files/` |
| Course | Same, in `content/teaching/` |
| CV | Replace `files/cv.pdf` |
| Home text | `content/home.md`; name/links in `site.yml` |

A paper with an `abstract:` field in its front matter gets its own page at `/research/<name>/`, with the
body as full text and optional `faq:`, `keywords:` and `jel:` lists. `make pdf` renders papers with
`pdf:` set into `files/` (needs pandoc and LaTeX; commit the PDF).

## Discoverability (search engines and LLMs)
Each build also writes a markdown copy of every page (`/research.md`, `/research/<name>.md`),
`/llms.txt` and `/llms-full.txt`, `sitemap.xml`, a `robots.txt` that admits AI crawlers, schema.org
JSON-LD (Person, ScholarlyArticle, FAQPage) and Google Scholar `citation_*` tags. Profile fields for
these are in `site.yml` (`description`, `bio`, `knows_about`).

Then run `./publish.sh "message"`. Preview first with `make serve`.
Files starting with `_` are ignored; `draft: true` hides an entry.
