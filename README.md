```
 █████
░░███
 ░███         ██████  █████ ███ █████ ████████  ████████   ██████   █████   █████
 ░███        ███░░███░░███ ░███░░███ ░░███░░███░░███░░███ ███░░███ ███░░   ███░░
 ░███       ░███ ░███ ░███ ░███ ░███  ░███ ░███ ░███ ░░░ ░███████ ░░█████ ░░█████
 ░███      █░███ ░███ ░░███████████   ░███ ░███ ░███     ░███░░░   ░░░░███ ░░░░███
 ███████████░░██████   ░░████░████    ░███████  █████    ░░██████  ██████  ██████
░░░░░░░░░░░  ░░░░░░     ░░░░ ░░░░     ░███░░░  ░░░░░      ░░░░░░  ░░░░░░  ░░░░░░
                                      ░███
                                      █████
                                     ░░░░░
```

**One Markdown folder, two protocols.** A tiny static site generator that
builds the same content as a http website (`out/www/`) and a Gemini capsule
(`out/gemini/`). There's a YAML file for configuration. Navigation is automatically
generated. Everything is Markdown, CSS, and templates designed to be accessible.

![pypi](https://img.shields.io/pypi/v/lowpress?color=black&cacheSeconds=300)
![license: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-black&cacheSeconds=300)
![python >=3.9](https://img.shields.io/badge/python-%3E%3D3.9-black&cacheSeconds=300)
![runtime deps: 1](https://img.shields.io/badge/runtime%20deps-1-black&cacheSeconds=300)

Demo: [lowpress.netlify.app](https://lowpress.netlify.app) is built by Lowpress on every commit.

## What it does

- Dated entries in `posts/`, undated pages in `pages/`, YAML frontmatter on both
- [lowdown](https://kristaps.bsd.lv/lowdown/) converts the Markdown and is the only external tool
- `out/gemini/index.gmi` doubles as a [gmisub](https://codeberg.org/oppenlab/gmisub) subscription feed, and both trees get an `atom.xml`
- Tag pages, a nested sitemap page, `sitemap.xml`, `robots.txt`, Open Graph tags, and a favicon are generated
- The capsule side follows Gemini conventions too: `robots.txt` with the virtual user-agents, a `favicon.txt` emoji, and a scaffolded `.well-known/security.txt`
- Every piece of output markup sits in `templates/web/` and `templates/gem/`, in `==` sectioned files with `{{TOKEN}}` placeholders. Delete the directory and the bundled defaults take over
- Pages can declare `nav: false` and `parent:` for nav order and back links
- There's no JavaScript, no tracking, no build step for readers

## Install

On macOS:

```sh
brew install brennanbrown/tap/lowpress
```

Elsewhere, two packages: `pipx` runs Lowpress and `lowdown` converts the
Markdown.

| platform | command |
|----------|---------|
| Debian/Ubuntu | `sudo apt install pipx lowdown` |
| Arch     | `sudo pacman -S python-pipx lowdown` |
| Fedora   | `sudo dnf install pipx lowdown` |
| NetBSD   | `pkgin install pipx lowdown` |

(AUR package pending, use `pipx` for now.)

Then:

```sh
pipx install lowpress
pipx ensurepath
```

(`pipx install .` from a clone builds from source instead.)

Or skip installing anything and run the container, as `lowdown` is bundled:

```sh
docker run -v "$PWD:/site" ghcr.io/brennanbrown/lowpress build
```

## Use

```sh
$ lowpress new mysite && cd mysite
$ lowpress
built 1 posts, 3 pages (1 drafts skipped), theme=style
  gemini -> out/gemini
  www    -> out/www
$ lowpress serve
serving out/www at http://localhost:8000/ (ctrl-c to stop)
```

`lowpress themes` renders the site once per `themes/*.css` under
`out/themes/` for side-by-side comparison. `lowpress pack` bundles each
tree as `dist/site.tar.gz` and `dist/capsule.tar.gz` (what SourceHut
Pages requires). `lowpress doctor` sanity-checks the site directory.
`lowpress clean` removes `out/`.

The scaffolded site documents itself on its `guide` and `customizing`
pages: install, content model, every `site.yaml` key, frontmatter,
themes, and templates.

## Deploy

Both outputs are static files. Copy each to its host:

```sh
rsync -avz out/www/    user@server:public_html/
rsync -avz out/gemini/ user@server:public_gemini/
```

### Netlify

For Netlify: `netlify deploy --dir=out/www --prod`, or commit `out/www/`
(remove `out/` from `.gitignore`) and let the bundled `netlify.toml`
set the publish directory.

To build on Netlify instead, copy `netlify-build.sh` from this repo into
the site, change `pip install -q .` to `pip install -q lowpress`, and
add `command = "bash netlify-build.sh"` to the site's `netlify.toml`.
It extracts the lowdown Debian packages and builds; the demo site runs
the same recipe.

### SourceHut Pages

For SourceHut Pages: `lowpress pack`, then
`hut pages publish -d yourdomain dist/site.tar.gz` (web) and the same
for `dist/capsule.tar.gz` (Gemini).

## Layout of a site

```
site.yaml      Title, author, intro, base URLs, link mode, theme, licenses
posts/         Entries: YYYY-MM-DD-slug.md with YAML frontmatter
pages/         Undated pages, added to nav by default
themes/        <name>.css files, `theme:` in site.yaml
fixtures/      Unpublished .md inside `lowpress themes` (design lab)
assets/        Static files copied to both output folders (favicon, og image)
templates/     web/ + gem/: output grouped into "==" sectioned
               files with {{TOKEN}} placeholders
netlify.toml   Publish directory for Netlify deploys
out/gemini/    Capsule (gemtext + gmisub index + atom + robots + favicon.txt)
out/www/       Site (HTML + tags + sitemap + atom + robots + sitemap.xml)
dist/          Tarballs written by `lowpress pack`
```

`posts/` is optional; a pages-only site builds fine. The same goes for `pages/`.

## Frontmatter

```yaml
---
title: my example post
tags: [poetry, meta]
draft: true
date: 2026-01-02
nav: false
parent: about
---
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). No comments in
code, markup in templates, and `pyyaml` + `lowdown` are
the only dependencies.

## License

AGPL-3.0-or-later (code). The default `site.yaml` marks generated
writing as CC BY-SA.
