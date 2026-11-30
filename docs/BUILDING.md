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

The established editorial order is retained; additional articles follow in
filename order. The generator replaces the generated `*.html` files and
`manifest.json` in `docs/posts/`, so handwritten files do not belong there.

## Tests

```sh
python3 -m unittest discover -s docs -p 'test_*.py' -v
```

The tests build in repository-local `.tmp/` space and verify deterministic
output, complete article coverage, Markdown rendering, navigation links,
responsive styling hooks, stale-output cleanup, and the absence of external
runtime assets.
