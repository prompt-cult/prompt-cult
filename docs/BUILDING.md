# Static site build

`docs/` is published as static files. The browser loads only local HTML and
CSS; Python and Markdown are build-time tools, not runtime dependencies.

## Requirements

- Python 3.9 or newer
- Markdown 3.10.2

Install the pinned build dependency and regenerate the site:

```sh
python3 -m pip install -r docs/requirements-build.txt
python3 docs/build.py
```

The generator discovers every `docs/articles/*.md` file. The first level-one
heading supplies the title and the first paragraph supplies the list excerpt.
Optional Markdown metadata (`title`, `description`, `date`, and `slug`) is
accepted at the start of an article; `description` and `date` are carried into
the generated document metadata rather than rendered as body text. It writes:

- `docs/index.html` — Home, with the first article open
- `docs/catalog.html` — skills, tooling, and related organisations
- `docs/posts/<slug>.html` — article permalink and iframe shell
- `docs/posts/<slug>-article.html` — standalone iframe document
- `docs/posts/manifest.json` — deterministic article inventory
- `docs/print.html` — every article in one semantic, JavaScript-free page
- `docs/plain.txt` — every article source in one plain-text/Markdown file
- `docs/llms.txt` — llmstxt.org site map with whole-site and source links
- `docs/robots.txt` — RFC 9309 crawl permission and sitemap pointer
- `docs/sitemap.xml` — sitemaps.org 0.90 inventory, aggregate page last

Every generated HTML page carries a self-canonical URL, meta description, and
Open Graph title/type/URL/description. `og:image` is omitted because the site
has no supported raster social image. The crawler surfaces contain only public
content already visible to readers; there is no hidden text, keyword stuffing,
cloaking, or invented freshness.

The established editorial order is retained; additional articles follow in
filename order. The generator replaces the generated `*.html` files and
`manifest.json` in `docs/posts/`, so handwritten files do not belong there.
`print.html` and `plain.txt` are generated from the same article sources as the
reader pages, so the single-fetch forms cannot drift from the site.
`docs/.nojekyll` disables Jekyll processing, so Markdown sources with YAML
front matter are published unchanged at their source URLs.

## Tests

```sh
python3 -m unittest discover -s docs -p 'test_*.py' -v
```

The tests build in repository-local `.tmp/` space and verify deterministic
output, complete article coverage, Markdown rendering, navigation links,
responsive styling hooks, stale-output cleanup, canonical/Open Graph metadata,
sitemap/llms/robots correctness, whole-site print/plain-text coverage, and the
absence of external runtime assets.

## Continuous checks

`.github/workflows/docs.yml` runs on documentation changes and manual dispatch.
It installs the pinned build dependency, regenerates the site, fails when the
generated files differ from the committed output, runs the unit suite, and
checks every generated HTML/Markdown file plus `README.md` with lychee. The
site's own production URLs are excluded from this pre-deploy gate because a
new page cannot be live until after CI; local paths and external links are
still checked, and the post-deploy live crawl verifies production. GitHub
Pages continues to publish `docs/` from `main`; the workflow is a quality gate,
not a second deployment path.
