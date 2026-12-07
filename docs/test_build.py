from __future__ import annotations

import hashlib
import importlib.util
import re
import shutil
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


REPO_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO_ROOT / "docs"
SCRATCH_DIR = REPO_ROOT / ".tmp"
GENERATED_ROOT_FILES = {
    "index.html",
    "catalog.html",
    "print.html",
    "plain.txt",
    "llms.txt",
    "robots.txt",
    "sitemap.xml",
    "posts/manifest.json",
}


def load_build_module():
    path = DOCS_DIR / "build.py"
    spec = importlib.util.spec_from_file_location("prompt_cult_docs_build", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class DocumentParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.urls = []
        self.text = []
        self.iframes = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        for name in ("href", "src"):
            if name in attributes:
                self.urls.append(attributes[name])
        if tag == "iframe":
            self.iframes.append(attributes)

    def handle_data(self, data):
        self.text.append(data)


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = load_build_module()

    def setUp(self):
        SCRATCH_DIR.mkdir(exist_ok=True)
        self.temporary_directory = tempfile.TemporaryDirectory(
            prefix="blog-build-test-", dir=SCRATCH_DIR
        )
        self.addCleanup(self.temporary_directory.cleanup)
        self.docs_dir = Path(self.temporary_directory.name) / "docs"
        (self.docs_dir / "articles").mkdir(parents=True)
        source_assets = DOCS_DIR / "assets"
        if source_assets.is_dir():
            shutil.copytree(source_assets, self.docs_dir / "assets")

    def write_article(self, name, content):
        (self.docs_dir / "articles" / name).write_text(content, encoding="utf-8")

    def copy_repository_articles(self):
        for source in sorted((DOCS_DIR / "articles").glob("*.md")):
            shutil.copyfile(source, self.docs_dir / "articles" / source.name)

    def snapshot(self):
        paths = [self.docs_dir / name for name in sorted(GENERATED_ROOT_FILES)]
        paths.extend(sorted((self.docs_dir / "posts").glob("*.html")))
        return {
            str(path.relative_to(self.docs_dir)): hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for path in paths
            if path.is_file()
        }

    def read_generated(self, relative_path):
        return (self.docs_dir / relative_path).read_text(encoding="utf-8")

    def test_build_is_deterministic(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        first = self.snapshot()
        self.build.build(self.docs_dir)
        self.assertEqual(first, self.snapshot())

    def test_checked_in_output_matches_generator(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        generated_paths = set(GENERATED_ROOT_FILES)
        generated_paths.update(
            str(path.relative_to(self.docs_dir))
            for path in (self.docs_dir / "posts").glob("*.html")
        )
        checked_in_paths = set(GENERATED_ROOT_FILES)
        checked_in_paths.update(
            str(path.relative_to(DOCS_DIR))
            for path in (DOCS_DIR / "posts").glob("*.html")
        )
        self.assertEqual(generated_paths, checked_in_paths)
        for relative_path in generated_paths:
            self.assertEqual(
                (self.docs_dir / relative_path).read_bytes(),
                (DOCS_DIR / relative_path).read_bytes(),
                relative_path,
            )

    def test_every_repository_article_is_represented(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        manifest = self.build.read_manifest(self.docs_dir)
        sources = {
            f"articles/{source.name}"
            for source in (self.docs_dir / "articles").glob("*.md")
        }
        self.assertEqual(sources, {post["source"] for post in manifest["posts"]})
        self.assertEqual(len(sources), len(manifest["posts"]))
        for post in manifest["posts"]:
            self.assertTrue((self.docs_dir / post["permalink"]).is_file())
            self.assertTrue((self.docs_dir / post["article"]).is_file())
            self.assertTrue((self.docs_dir / post["source"]).is_file())

    def test_rendered_article_bodies_match_sources_exactly(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        for source in sorted((self.docs_dir / "articles").glob("*.md")):
            expected, _ = self.build.render_markdown(
                source.read_text(encoding="utf-8")
            )
            article = self.read_generated(
                f"posts/{source.stem}-article.html"
            )
            match = re.search(
                r'<article class="article-body">\n(.*?)\n    </article>',
                article,
                flags=re.DOTALL,
            )
            self.assertIsNotNone(match, source.name)
            self.assertEqual(expected.strip(), match.group(1).strip(), source.name)

    def test_markdown_content_and_features_are_preserved(self):
        self.write_article(
            "alpha.md",
            """# Alpha title

Alpha lead with **bold text** and a [reference](https://example.com/reference).

## Details

- first item
- second item

```python
print("code-marker")
```

| Name | Value |
| --- | --- |
| table-marker | 42 |
""",
        )
        self.build.build(self.docs_dir)
        article = self.read_generated("posts/alpha-article.html")
        parser = DocumentParser()
        parser.feed(article)
        text = " ".join(parser.text)
        for marker in (
            "Alpha title",
            "Alpha lead",
            "bold text",
            "first item",
            "second item",
            "code-marker",
            "table-marker",
        ):
            self.assertIn(marker, text)
        self.assertIn("<strong>bold text</strong>", article)
        self.assertIn(
            '<a href="https://example.com/reference" '
            'rel="noopener noreferrer" target="_blank">',
            article,
        )
        self.assertIn("<table>", article)

    def test_frontmatter_is_metadata_not_visible_body(self):
        self.write_article(
            "frontmatter.md",
            """---
title: "Metadata title"
description: "Metadata description."
date: 2026-11-30
slug: frontmatter
---

# Visible title

Visible article body.
""",
        )
        self.build.build(self.docs_dir)
        article = self.read_generated("posts/frontmatter-article.html")
        self.assertNotIn("Metadata title", article)
        self.assertNotIn("slug: frontmatter", article)
        self.assertIn("Visible title", article)
        self.assertIn("Visible article body.", article)
        self.assertIn('name="description" content="Metadata description."', article)
        self.assertIn('<time datetime="2026-11-30">2026-11-30</time>', article)
        post = self.build.read_manifest(self.docs_dir)["posts"][0]
        self.assertEqual("2026-11-30", post["date"])
        self.assertEqual("Metadata description.", post["description"])

    def test_home_shell_and_permalink_contract(self):
        self.write_article("alpha.md", "# Alpha\n\nFirst article.\n")
        self.write_article("beta.md", "# Beta\n\nSecond article.\n")
        self.build.build(self.docs_dir)
        home = self.read_generated("index.html")
        parser = DocumentParser()
        parser.feed(home)
        self.assertEqual("posts/alpha-article.html", parser.iframes[0]["src"])
        self.assertEqual(1, home.count('aria-current="page"'))

        for slug in ("alpha", "beta"):
            shell = self.read_generated(f"posts/{slug}.html")
            self.assertIn('href="../index.html"', shell)
            self.assertIn(f'href="{slug}.html"', shell)
            self.assertIn(f'href="../articles/{slug}.md"', shell)
            self.assertIn(f'src="{slug}-article.html"', shell)
            self.assertEqual(1, shell.count('aria-current="page"'))

    def test_editorial_order_is_stable_and_new_posts_are_sorted(self):
        self.write_article("zeta.md", "# Zeta\n\nLast by filename.\n")
        self.write_article("alpha.md", "# Alpha\n\nFirst by filename.\n")
        self.write_article(
            "vanilla-pod-js-consolidated.md",
            "# Vanilla\n\nEstablished lead article.\n",
        )
        self.build.build(self.docs_dir)
        manifest = self.build.read_manifest(self.docs_dir)
        self.assertEqual(
            ["vanilla-pod-js-consolidated", "alpha", "zeta"],
            [post["slug"] for post in manifest["posts"]],
        )

    def test_all_generated_local_links_resolve(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        pages = [
            self.docs_dir / "index.html",
            self.docs_dir / "catalog.html",
            self.docs_dir / "print.html",
        ]
        pages.extend(sorted((self.docs_dir / "posts").glob("*.html")))
        for page in pages:
            parser = DocumentParser()
            parser.feed(page.read_text(encoding="utf-8"))
            for url in parser.urls:
                parsed = urlsplit(url)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                target = (page.parent / parsed.path).resolve()
                self.assertTrue(target.exists(), f"{page.name}: missing {url}")

    def test_runtime_has_no_external_assets_or_sponsors(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        generated = "\n".join(
            path.read_text(encoding="utf-8")
            for path in [
                self.docs_dir / "index.html",
                self.docs_dir / "catalog.html",
                self.docs_dir / "print.html",
                *sorted((self.docs_dir / "posts").glob("*.html")),
                self.docs_dir / "assets" / "site.css",
            ]
        )
        self.assertNotIn("<script", generated.lower())
        self.assertNotIn("sponsor", generated.lower())
        self.assertNotIn("@import", generated)
        self.assertNotIn("url(http", generated)
        self.assertIn("@media (max-width: 760px)", generated)

    def test_catalog_preserves_organization_links(self):
        self.write_article("alpha.md", "# Alpha\n\nFirst article.\n")
        self.build.build(self.docs_dir)
        catalog = self.read_generated("catalog.html")
        self.assertIn("skills/vanilla-pod-js/SKILL.md", catalog)
        self.assertIn("prompt-cult/json-type-definition-RFC-8927", catalog)
        self.assertIn("https://github.com/lua-lunet", catalog)
        self.assertIn('href="index.html"', catalog)

    def test_every_html_page_has_self_canonical_and_open_graph(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        pages = [
            self.docs_dir / "index.html",
            self.docs_dir / "catalog.html",
            self.docs_dir / "print.html",
            *sorted((self.docs_dir / "posts").glob("*.html")),
        ]
        for page in pages:
            relative_path = page.relative_to(self.docs_dir).as_posix()
            canonical = self.build.SITE_URL + relative_path
            html = page.read_text(encoding="utf-8")
            self.assertIn(f'<link rel="canonical" href="{canonical}">', html)
            self.assertIn('<meta name="description" content="', html)
            self.assertIn('<meta property="og:title" content="', html)
            self.assertIn('<meta property="og:type" content="', html)
            self.assertIn(f'<meta property="og:url" content="{canonical}">', html)
            self.assertIn('<meta property="og:description" content="', html)

    def test_sitemap_lists_all_content_and_print_last(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        sitemap = self.read_generated("sitemap.xml")
        locations = re.findall(r"<loc>(.*?)</loc>", sitemap)
        manifest = self.build.read_manifest(self.docs_dir)
        expected = [
            self.build.SITE_URL + "index.html",
            self.build.SITE_URL + "catalog.html",
        ]
        for post in manifest["posts"]:
            expected.extend(
                [
                    self.build.SITE_URL + post["permalink"],
                    self.build.SITE_URL + post["article"],
                ]
            )
        expected.append(self.build.SITE_URL + "print.html")
        self.assertEqual(expected, locations)

    def test_llms_lists_whole_site_and_every_source(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        llms = self.read_generated("llms.txt")
        self.assertIn(f"({self.build.SITE_URL}print.html)", llms)
        self.assertIn(f"({self.build.SITE_URL}plain.txt)", llms)
        manifest = self.build.read_manifest(self.docs_dir)
        for post in manifest["posts"]:
            self.assertIn(f"({self.build.SITE_URL}{post['permalink']})", llms)
            self.assertIn(f"({self.build.SITE_URL}{post['source']})", llms)

    def test_plain_text_contains_every_article_source(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        plain = self.read_generated("plain.txt")
        self.assertNotIn("<html", plain.lower())
        for source in sorted((self.docs_dir / "articles").glob("*.md")):
            self.assertIn(source.read_text(encoding="utf-8").rstrip(), plain)

    def test_print_page_contains_every_article_without_iframe(self):
        self.copy_repository_articles()
        self.build.build(self.docs_dir)
        print_page = self.read_generated("print.html")
        self.assertNotIn("<iframe", print_page.lower())
        for source in sorted((self.docs_dir / "articles").glob("*.md")):
            expected, _ = self.build.render_markdown(
                source.read_text(encoding="utf-8")
            )
            # print.html lives at docs/, so the build rewrites article-relative
            # asset links one level shallower; expect the embedded form
            expected = expected.replace('"../assets/', '"assets/').replace("'../assets/", "'assets/")
            self.assertIn(expected.strip(), print_page)

    def test_robots_allows_crawling_and_points_to_sitemap(self):
        self.write_article("alpha.md", "# Alpha\n\nFirst article.\n")
        self.build.build(self.docs_dir)
        robots = self.read_generated("robots.txt")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Allow: /", robots)
        self.assertIn(f"Sitemap: {self.build.SITE_URL}sitemap.xml", robots)

    def test_pages_jekyll_processing_is_disabled(self):
        self.assertTrue((DOCS_DIR / ".nojekyll").is_file())

    def test_stale_generated_pages_are_removed(self):
        self.write_article("alpha.md", "# Alpha\n\nFirst article.\n")
        posts_dir = self.docs_dir / "posts"
        posts_dir.mkdir()
        (posts_dir / "stale.html").write_text("stale", encoding="utf-8")
        self.build.build(self.docs_dir)
        self.assertFalse((posts_dir / "stale.html").exists())

    def test_invalid_article_input_is_rejected(self):
        self.write_article("missing-title.md", "No level-one heading.\n")
        with self.assertRaisesRegex(ValueError, "level-one heading"):
            self.build.build(self.docs_dir)
        (self.docs_dir / "articles" / "missing-title.md").unlink()
        self.write_article("Bad Slug.md", "# Bad slug\n\nUnsafe output name.\n")
        with self.assertRaisesRegex(ValueError, "slug"):
            self.build.build(self.docs_dir)

    def test_empty_article_directory_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "No Markdown articles"):
            self.build.build(self.docs_dir)


if __name__ == "__main__":
    unittest.main()
