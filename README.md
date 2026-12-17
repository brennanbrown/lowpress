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

**one markdown folder, two protocols.** a small static site generator that
builds the same content as a web site (`out/www/`) and a gemini capsule
(`out/gemini/`). one yaml file of configuration. Everything is
markdown, css, and templates you can read and edit.

![pypi](https://img.shields.io/pypi/v/lowpress?color=black)
![license: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-black)
![python >=3.9](https://img.shields.io/badge/python-%3E%3D3.9-black)
![runtime deps: 1](https://img.shields.io/badge/runtime%20deps-1-black)

## what it does

- dated entries in `posts/`, undated pages in `pages/`, yaml frontmatter on both
- [lowdown](https://kristaps.bsd.lv/lowdown/) converts the markdown and is the only external tool
- `out/gemini/index.gmi` doubles as a [gmisub](https://codeberg.org/oppenlab/gmisub) subscription feed, and both get an `atom.xml`
- tag pages, a nested sitemap page, `sitemap.xml`, `robots.txt`, Open Graph tags, and favicon are generated
- every piece of output markup sits in `templates/web/` and `templates/gem/`, some `==` sectioned files with `{{TOKEN}}` placeholders. Delete the directory and the bundled defaults take over
- pages can declare `nav: false` and `parent:` for nav order and back links
- no javascript, no tracking, no build step for readers

## install

Two packages: `pipx` runs Lowpress, `lowdown` converts the markdown.

| platform | command |
|----------|---------|
| macOS    | `brew install pipx lowdown` |
| Debian/Ubuntu | `sudo apt install pipx lowdown` |
| Arch     | `sudo pacman -S python-pipx lowdown` |
| Fedora   | `sudo dnf install pipx lowdown` |
| NetBSD   | `pkgin install pipx lowdown` |

then:

```sh
pipx install lowpress
pipx ensurepath
```

(`pipx install .` from a clone works the same while it is pre-release.)

## use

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
`out/themes/` for side-by-side comparison. `lowpress clean` removes `out/`.

The scaffolded site documents itself on its `guide` and `customizing`
pages: install, content model, every `site.yaml` key, frontmatter,
themes, and templates.

## deploy

Both output trees are static files. Copy each to its host:

```sh
rsync -avz out/www/    user@server:public_html/
rsync -avz out/gemini/ user@server:public_gemini/
```

For Netlify: `netlify deploy --dir=out/www --prod`, or commit `out/www/`
and let the bundled `netlify.toml` set the publish directory.

## layout of a site

```
site.yaml      title, author, intro, base urls, link mode, theme, licenses
posts/         entries: YYYY-MM-DD-slug.md with yaml frontmatter
pages/         undated pages; join the slash-separated nav
themes/        <name>.css files; `theme:` in site.yaml picks one
fixtures/      unpublished .md rendered inside `lowpress themes` (design lab)
assets/        static files copied to both output trees (favicon, og image)
templates/     web/ + gem/: output fragments grouped into == sectioned
               files with {{TOKEN}} placeholders
netlify.toml   publish directory for Netlify deploys
out/gemini/    capsule tree (gemtext + gmisub index + atom.xml)
out/www/       site tree (html + tags + sitemap + atom + robots + sitemap.xml)
```

`posts/` is optional, a pages-only site builds fine. Same goes for`pages/`.

## frontmatter

```yaml
---
title: my post
tags: [poetry, meta]
draft: true
date: 2026-01-02
nav: false
parent: about
---
```

## contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Mo comments in
code, markup in templates, and `pyyaml` + `lowdown` are
the only dependencies.

## license

AGPL-3.0-or-later (code). The default `site.yaml` attributes generated
writing as CC BY-SA.
