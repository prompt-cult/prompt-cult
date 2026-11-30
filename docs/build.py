#!/usr/bin/env python3
"""Build the prompt-cult static journal with Python-Markdown 3.10.2."""

from __future__ import annotations

import argparse
import html
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path


REQUIRED_MARKDOWN_VERSION = "3.10.2"
MARKDOWN_EXTENSIONS = ["extra", "meta", "sane_lists"]
SITE_TITLE = "prompt-cult — field notes"
REPOSITORY_URL = "https://github.com/prompt-cult/prompt-cult"
SLUG_PATTERN = re.compile(r"[a-z0-9][a-z0-9-]*\Z")
EDITORIAL_ORDER = (
    "vanilla-pod-js-consolidated",
    "total-recall-and-org-tools",
    "lua-lunet-uvrr-core-week",
    "lua-lunet-lunet-locks-week",
    "lua-lunet-paxe-core-week",
    "lua-lunet-lunet-corfu-week",
    "lua-lunet-tbio-core-week",
)


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    excerpt: str
    source: str
    permalink: str
    article: str
    date: str = ""
    description: str = ""

    def manifest_entry(self):
        entry = {
            "slug": self.slug,
            "title": self.title,
            "excerpt": self.excerpt,
            "source": self.source,
            "permalink": self.permalink,
            "article": self.article,
        }
        if self.date:
            entry["date"] = self.date
        if self.description:
            entry["description"] = self.description
        return entry


class ArticleMetadataParser(HTMLParser):
    """Collect the first rendered h1 and paragraph without altering the body."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1_count = 0
        self._in_h1 = False
        self._in_first_paragraph = False
        self._paragraph_complete = False
        self._title = []
        self._excerpt = []

    def handle_starttag(self, tag, attrs):
        if tag == "h1":
            self.h1_count += 1
            self._in_h1 = True
        elif tag == "p" and not self._paragraph_complete:
            self._in_first_paragraph = True

    def handle_endtag(self, tag):
        if tag == "h1":
            self._in_h1 = False
        elif tag == "p" and self._in_first_paragraph:
            self._in_first_paragraph = False
            self._paragraph_complete = True

    def handle_data(self, data):
        if self._in_h1:
            self._title.append(data)
        if self._in_first_paragraph:
            self._excerpt.append(data)

    @staticmethod
    def normalize(parts):
        return " ".join("".join(parts).split())

    @property
    def title(self):
        return self.normalize(self._title)

    @property
    def excerpt(self):
        return self.normalize(self._excerpt)


def escape(value):
    return html.escape(value, quote=True)


def render_markdown(source):
    try:
        import markdown
    except ImportError as error:
        raise RuntimeError(
            "Markdown is required. Install docs/requirements-build.txt first."
        ) from error

    if markdown.__version__ != REQUIRED_MARKDOWN_VERSION:
        raise RuntimeError(
            "Markdown "
            f"{REQUIRED_MARKDOWN_VERSION} is required; "
            f"found {markdown.__version__}. Install docs/requirements-build.txt."
        )

    parser = markdown.Markdown(
        extensions=MARKDOWN_EXTENSIONS,
        output_format="html",
    )
    body = parser.convert(source)
    metadata = {
        key: normalize_metadata(values)
        for key, values in parser.Meta.items()
    }
    return body, metadata


def normalize_metadata(values):
    value = " ".join(values).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def article_sort_key(path):
    rank = {slug: index for index, slug in enumerate(EDITORIAL_ORDER)}
    return (rank.get(path.stem, len(rank)), path.name)


def read_post(path, docs_dir):
    slug = path.stem
    if not SLUG_PATTERN.fullmatch(slug):
        raise ValueError(
            f"Article {path.name} has an invalid slug; use lowercase letters, "
            "numbers, and single hyphens."
        )

    source = path.read_text(encoding="utf-8")
    body, frontmatter = render_markdown(source)
    metadata = ArticleMetadataParser()
    metadata.feed(body)
    metadata.close()

    if metadata.h1_count == 0 or not metadata.title:
        raise ValueError(
            f"Article {path.name} must contain a non-empty level-one heading."
        )
    if not metadata.excerpt:
        raise ValueError(
            f"Article {path.name} must contain a paragraph after its title."
        )

    return Post(
        slug=slug,
        title=metadata.title,
        excerpt=metadata.excerpt,
        source=f"articles/{path.name}",
        permalink=f"posts/{slug}.html",
        article=f"posts/{slug}-article.html",
        date=frontmatter.get("date", ""),
        description=frontmatter.get("description", ""),
    ), body


def post_list(posts, current_slug, is_home):
    items = []
    for index, post in enumerate(posts, start=1):
        current = post.slug == current_slug
        current_attribute = ' aria-current="page"' if current else ""
        href = post.permalink if is_home else Path(post.permalink).name
        items.append(
            f"""          <li>
            <a class="post-link{" is-current" if current else ""}" href="{href}"{current_attribute}>
              <span class="post-number">{index:02d}</span>
              <span class="post-copy">
                <span class="post-title">{escape(post.title)}</span>
                <span class="post-excerpt">{escape(post.excerpt)}</span>
              </span>
              <span class="post-arrow" aria-hidden="true">↗</span>
            </a>
          </li>"""
        )
    return "\n".join(items)


def page_head(title, description, stylesheet):
    icon_href = f"{stylesheet.rsplit('/', 1)[0]}/favicon.svg"
    return f"""  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="color-scheme" content="light">
    <meta name="description" content="{escape(description)}">
    <title>{escape(title)}</title>
    <link rel="icon" href="{icon_href}" type="image/svg+xml">
    <link rel="stylesheet" href="{stylesheet}">
  </head>"""


def render_shell(post, posts, is_home=False):
    prefix = "" if is_home else "../"
    home_href = "index.html" if is_home else "../index.html"
    catalog_href = "catalog.html" if is_home else "../catalog.html"
    permalink_href = post.permalink if is_home else Path(post.permalink).name
    source_href = prefix + post.source
    iframe_source = post.article if is_home else Path(post.article).name
    document_title = SITE_TITLE if is_home else f"{post.title} — prompt-cult"
    return f"""<!doctype html>
<html lang="en">
{page_head(document_title, post.description or post.excerpt, prefix + "assets/site.css")}
<body>
  <a class="skip-link" href="#reader">Skip to article</a>
  <div class="site-shell">
    <aside class="sidebar">
      <a class="brand" href="{home_href}" aria-label="prompt-cult field notes home">
        <span class="brand-mark" aria-hidden="true">p/</span>
        <span class="brand-name"><strong>prompt-cult</strong><span>field notes</span></span>
      </a>
      <p class="sidebar-intro">Skills, documentation, sessions, and the work behind them.</p>
      <div class="section-label"><span>Dispatches</span><span>{len(posts):02d}</span></div>
      <nav class="post-navigation" aria-label="Articles">
        <ol class="post-list">
{post_list(posts, post.slug, is_home)}
        </ol>
      </nav>
      <footer class="sidebar-footer">
        <a href="{catalog_href}">Skills &amp; tools</a>
        <a href="{REPOSITORY_URL}" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>
      </footer>
    </aside>
    <main class="reader" id="reader">
      <header class="reader-toolbar">
        <a class="home-link" href="{home_href}"><span aria-hidden="true">←</span> Home</a>
        <div class="reader-actions">
          <a href="{permalink_href}">Permalink</a>
          <a class="source-link" href="{source_href}" target="_blank" rel="noopener noreferrer">Source <span>.md</span></a>
        </div>
      </header>
      <div class="reader-frame">
        <iframe src="{iframe_source}" title="Read {escape(post.title)}" loading="eager"></iframe>
      </div>
    </main>
  </div>
</body>
</html>
"""


def render_article(post, index, body):
    date_markup = (
        f' / <time datetime="{escape(post.date)}">{escape(post.date)}</time>'
        if post.date
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
{page_head(f"{post.title} — prompt-cult", post.description or post.excerpt, "../assets/site.css")}
<body class="article-page">
  <main class="article-document">
    <header class="article-meta">
      <span>Field note {index:02d}{date_markup}</span>
      <span>prompt-cult</span>
    </header>
    <article class="article-body">
{body}
    </article>
    <footer class="article-footer">
      <a href="../index.html" target="_top">← All field notes</a>
      <a href="{post.slug}.html" target="_top">Permalink</a>
      <a href="../articles/{post.slug}.md" target="_blank" rel="noopener noreferrer">Source Markdown</a>
    </footer>
  </main>
</body>
</html>
"""


def render_catalog():
    return f"""<!doctype html>
<html lang="en">
{page_head("Skills & tools — prompt-cult", "Skills, tooling, and related organisations from prompt-cult.", "assets/site.css")}
<body class="catalog-page">
  <header class="catalog-header">
    <a class="brand brand-on-light" href="index.html" aria-label="prompt-cult field notes home">
      <span class="brand-mark" aria-hidden="true">p/</span>
      <span class="brand-name"><strong>prompt-cult</strong><span>field notes</span></span>
    </a>
    <a class="catalog-home" href="index.html"><span aria-hidden="true">←</span> Home</a>
  </header>
  <main class="catalog">
    <p class="catalog-kicker">Organization catalogue</p>
    <h1>Small tools.<br>Clear provenance.</h1>
    <p class="catalog-lede">Skills, documentation, sessions, and articles. Skills are how-to run-throughs with green fixtures that prove every claim.</p>

    <section class="catalog-section" aria-labelledby="skills-heading">
      <h2 id="skills-heading">Skills</h2>
      <article class="catalog-card">
        <p class="card-index">01 / Skill</p>
        <h3>vanilla-pod-js</h3>
        <p>Framework-free browser JavaScript with JTD schemas compiled ahead of time into dependency-free validators, frozen immutable data at the trust boundary, typed fetchers over NDJSON row streams that fail closed, and type checking without transpiling. The first skill in the catalog.</p>
        <ul>
          <li><a href="https://github.com/prompt-cult/prompt-cult/blob/2026.11.06/skills/vanilla-pod-js/SKILL.md" target="_blank" rel="noopener noreferrer">Skill run-through <span aria-hidden="true">↗</span></a></li>
          <li><a href="https://github.com/prompt-cult/prompt-cult/tree/2026.11.06/skills/vanilla-pod-js/fixture" target="_blank" rel="noopener noreferrer">Runnable fixture <span aria-hidden="true">↗</span></a></li>
        </ul>
      </article>
    </section>

    <section class="catalog-section" aria-labelledby="tooling-heading">
      <h2 id="tooling-heading">Tooling in this organisation</h2>
      <article class="catalog-card">
        <p class="card-index">02 / Tooling</p>
        <h3>json-type-definition-RFC-8927</h3>
        <p>Ahead-of-time RFC 8927 JTD code generator (jtd-codegen) with compatibility suites for JavaScript, Lua, Python, Rust, and WASM. The generator that vanilla-pod-js builds on.</p>
        <ul>
          <li><a href="https://github.com/prompt-cult/json-type-definition-RFC-8927" target="_blank" rel="noopener noreferrer">Repository <span aria-hidden="true">↗</span></a></li>
          <li><a href="https://github.com/prompt-cult/json-type-definition-RFC-8927/releases" target="_blank" rel="noopener noreferrer">Prebuilt binaries <span aria-hidden="true">↗</span></a></li>
        </ul>
      </article>
    </section>

    <section class="catalog-section" aria-labelledby="related-heading">
      <h2 id="related-heading">Related organisations</h2>
      <article class="catalog-card">
        <p class="card-index">03 / Constellation</p>
        <h3>lua-lunet</h3>
        <p>Lua and LuaJIT tooling in the same constellation.</p>
        <ul>
          <li><a href="https://github.com/lua-lunet" target="_blank" rel="noopener noreferrer">github.com/lua-lunet <span aria-hidden="true">↗</span></a></li>
        </ul>
      </article>
    </section>
  </main>
  <footer class="catalog-footer">
    <span>prompt-cult/prompt-cult</span>
    <span>Served as static files from <code>docs/</code>.</span>
  </footer>
</body>
</html>
"""


def render_manifest(posts):
    manifest = {
        "schemaVersion": 1,
        "title": SITE_TITLE,
        "home": "index.html",
        "catalog": "catalog.html",
        "posts": [post.manifest_entry() for post in posts],
    }
    return json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"


def write_if_changed(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(content)


def read_manifest(docs_dir):
    return json.loads((docs_dir / "posts" / "manifest.json").read_text(encoding="utf-8"))


def build(docs_dir):
    docs_dir = Path(docs_dir).resolve()
    articles_dir = docs_dir / "articles"
    sources = sorted(articles_dir.glob("*.md"), key=article_sort_key)
    if not sources:
        raise ValueError(f"No Markdown articles found in {articles_dir}.")

    rendered = [read_post(source, docs_dir) for source in sources]
    posts = [post for post, body in rendered]
    outputs = {
        Path("index.html"): render_shell(posts[0], posts, is_home=True),
        Path("catalog.html"): render_catalog(),
        Path("posts/manifest.json"): render_manifest(posts),
    }
    for index, (post, body) in enumerate(rendered, start=1):
        outputs[Path(post.permalink)] = render_shell(post, posts)
        outputs[Path(post.article)] = render_article(post, index, body)

    posts_dir = docs_dir / "posts"
    posts_dir.mkdir(parents=True, exist_ok=True)
    for stale in posts_dir.glob("*.html"):
        stale.unlink()

    for relative_path, content in outputs.items():
        write_if_changed(docs_dir / relative_path, content)
    return posts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--docs-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="documentation directory (default: the directory containing build.py)",
    )
    args = parser.parse_args()
    posts = build(args.docs_dir)
    print(f"Generated {len(posts)} articles in {args.docs_dir.resolve()}")


if __name__ == "__main__":
    main()
