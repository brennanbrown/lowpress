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

**One Markdown folder, three protocols.** A tiny static site generator where you
write Markdown and have a http website (`out/www/`), a Gemini capsule
(`out/gemini/`), and (opt-in) a legacy site (`out/oldweb/`, HTML 4
for Netscape-era machines, Lynx, and retro hardware) built. There's a YAML file
for configuration. Navigation is automatically generated. Everything is Markdown,
CSS, and templates designed to be accessible.

> [!NOTE]
> Lowpress is unfinished and being **actively developed (alpha)**.
> There will be major changes between releases. If you are crazy
> enough to use this as your daily driver, pin your version and read
> the [changelog](CHANGELOG.md) to know what's changed.

![pypi](https://img.shields.io/pypi/v/lowpress?color=black&cacheSeconds=300)
![license: AGPL-3.0-or-later](https://img.shields.io/badge/license-AGPL--3.0--or--later-black&cacheSeconds=300)
![python >=3.9](https://img.shields.io/badge/python-%3E%3D3.9-black&cacheSeconds=300)
![runtime deps: 1](https://img.shields.io/badge/runtime%20deps-1-black&cacheSeconds=300)

Demo Site: [lowpress.netlify.app](https://lowpress.netlify.app) is built by Lowpress on every commit.

## Badges

<p>
<img src="brand/badge-light.gif" width="88" height="31" alt="Lowpress badge, light, animated">
<img src="brand/badge-dark.gif" width="88" height="31" alt="Lowpress badge, dark, animated">
<img src="brand/badge-light.jpg" width="88" height="31" alt="Lowpress badge, light, static">
<img src="brand/badge-dark.jpg" width="88" height="31" alt="Lowpress badge, dark, static">
</p>
<p>
<img src="brand/built-with-lowpress-light.gif" width="88" height="31" alt="Built with Lowpress badge, light, animated">
<img src="brand/built-with-lowpress-dark.gif" width="88" height="31" alt="Built with Lowpress badge, dark, animated">
<img src="brand/built-with-lowpress-light.jpg" width="88" height="31" alt="Built with Lowpress badge, light, static">
<img src="brand/built-with-lowpress-dark.jpg" width="88" height="31" alt="Built with Lowpress badge, dark, static">
</p>

## What it does

- Dated entries in `posts/`, undated pages in `pages/`, YAML frontmatter on both
- [lowdown](https://kristaps.bsd.lv/lowdown/) converts the Markdown
- `out/gemini/index.gmi` doubles as a [gmisub](https://git.sr.ht/~callum/gmisub) subscription feed, and both the web and gemini output have a `atom.xml` feed.
- Tag pages, sitemap, `sitemap.xml`, `robots.txt`, Open Graph tags, and favicon are all generated
- Capsule generation follows typical Gemini conventions. `robots.txt` is generated with virtual user-agents, a `favicon.txt` emoji, and a ready-made `.well-known/security.txt`
- All output markup is in `templates/web/` and `templates/gem/`, in `==` sectioned files with `{{TOKEN}}` placeholders.
- Pages can declare `nav: false` and `parent:` for nav order and back links
- `oldweb: true` in `site.yaml` will enable generation of a third site  at `out/oldweb/`, HTML 4.01 Transitional, `iso-8859-1`, table layout, no CSS.
- There's zero JavaScript anywhere, no tracking, and no build step for readers

## What it's built on

Lowpress uses pre-existing open-source tools, rather than being build from scratch:

- [Python](https://github.com/python/cpython) 3.9 or newer. Apart from PyYAML, Lowpress only uses the standard library.
- [PyYAML](https://github.com/yaml/pyyaml) is a runtime dependency for `site.yaml` and frontmatter. When [libyaml](https://github.com/yaml/libyaml) is available, Lowpress uses PyYAML's faster C loader.
- [lowdown](https://github.com/kristapsdz/lowdown) is the Markdown engine and what the project is named after. Lowpress shells to `lowdown` CLI or uses `liblowdown` in-process when the shared library is installed.
- [OpenSSL](https://github.com/openssl/openssl) or [LibreSSL](https://github.com/libressl/portable) are optional. `lowpress new` uses an `openssl` command on `PATH` to generate the starter Gemini identity certificate.
- [gmisub](https://git.sr.ht/~callum/gmisub) is not a dependency, but the generated capsule index follows the subscription format gmisub reads.

All outputs likewise use existing formats and conventions: Markdown and YAML for input. HTML and CSS for the web, HTML 4.01 for the oldweb, gemtext for Gemini, Atom, Open Graph and Twitter card metadata, `robots.txt`, `sitemap.xml`, `security.txt`, and Gemini `favicon.txt` generated in the output.

Development and packaging use [setuptools](https://github.com/pypa/setuptools), [pytest](https://github.com/pytest-dev/pytest), and [Ruff](https://github.com/astral-sh/ruff). [pipx](https://github.com/pypa/pipx) is the recommended installer. The demo site deployment paths use [Netlify CLI](https://github.com/netlify/cli) and sourcehut's [hut](https://git.sr.ht/~xenrox/hut) CLI tool, but neither is required.

## Install

On macOS:

```sh
brew install brennanbrown/tap/lowpress
```

Elsewhere, only two packages are required: `pipx` runs Lowpress
and `lowdown` converts Markdown.

| platform | command |
|----------|---------|
| Debian/Ubuntu | `sudo apt install pipx lowdown` |
| Arch     | `sudo pacman -S python-pipx lowdown` |
| Fedora   | `sudo dnf install pipx lowdown` |
| NetBSD   | `pkgin install pipx lowdown` |

(AUR package pending! Use `pipx` for now.)

Then:

```sh
pipx install lowpress
pipx ensurepath
```

(`pipx install .` from a clone builds from source instead.)

Or skip installation and run the container, as `lowdown` is bundled:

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

### Commands

- `lowpress themes` generates the site with every `themes/*.css` in
`out/themes/` for easy side-by-side comparison.
- `lowpress pack` bundles the output as both `dist/site.tar.gz`
and `dist/capsule.tar.gz` for SourceHut Pages.
- `lowpress doctor` checks the site directory for problems.
- `lowpress clean` deletes `out/`.
- `lowpress new` generates a site containing the demo pages,
`guide.md` and `customizing.md`, as well as the content model,
every `site.yaml` key, frontmatter, themes, and templates.

## Deploy

Both outputs are static files, you only need to copy them to their host:

```sh
rsync -avz out/www/    user@server:public_html/
rsync -avz out/gemini/ user@server:public_gemini/

# if running a site for older hardare:
rsync -avz out/oldweb/    user@server:public_html/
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
for `dist/capsule.tar.gz` (Gemini); `dist/oldweb.tar.gz` too if enabled.

## Layout of a site

```
site.yaml      Title, author, intro, base URLs, link mode, theme, licenses
posts/         Entries: YYYY-MM-DD-slug.md with YAML frontmatter
pages/         Undated pages, added to nav by default
themes/        <name>.css files, `theme:` in site.yaml
fixtures/      Unpublished .md in `lowpress themes` (design lab)
assets/        Static files copied to both output folders (favicon, og image)
templates/     web/ + gem/ + oldweb/: output grouped into "==" sectioned
               files with {{TOKEN}} placeholders
netlify.toml   Publish directory for Netlify deploys
out/gemini/    Capsule (gemtext + gmisub index + atom + robots + favicon.txt)
out/www/       Site (HTML + tags + sitemap + atom + robots + sitemap.xml)
out/oldweb/    Retro site (HTML 4.01, only if `oldweb: true`)
dist/          Tarballs written by `lowpress pack` for SourceHut Pages
```

Both `posts/` and `pages/` are optional, you can have a site that's
only posts or only pages.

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

See [CONTRIBUTING.md](CONTRIBUTING.md). Documentation is
in the demo site, rather than in comments in the code,
markup is in `lowpress/skel/templates`.
Only`pyyaml` + `lowdown` are dependences for the project,
please don't add more.

## Support

Lowpress is free and libre. If it's useful to you, you can support my work:

- Join the [Toonie Club](https://brennan.day/toonie-club/) through [Ko-fi](https://ko-fi.com/brennan), [GitHub Sponsors](https://github.com/sponsors/brennanbrown), [Patreon](https://patreon.com/brennankbrown), or [Buy Me a Coffee](https://buymeacoffee.com/brennan) to support regularly.
- One-time tip through [Ko-fi](https://ko-fi.com/brennan) or [PayPal](https://paypal.me/brennankbrown)
- Berry House: support community and open-source work through [Open Collective](https://opencollective.com/berryhouse)
- Star this repository, report bugs, contribute fixes, or share Lowpress with someone who'd use it!

## License

AGPL-3.0-or-later (code). The default `site.yaml` marks generated
writing as CC BY-SA.
