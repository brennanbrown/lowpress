---
title: guide
---

Lowpress builds one folder of markdown into two sites: `out/www/` (an HTTPS website) and `out/gemini/` (a Gemini capsule). Enabling `oldweb: true` in the `site.yaml` config file generates a third site in `out/oldweb/` using HTML 4.01 for legacy browsers and old hardware.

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

## Install

Two packages are required: `pipx` runs Lowpress, `lowdown` converts the Markdown.

| platform | command |
|----------|---------|
| macOS | `brew install pipx lowdown` |
| Debian/Ubuntu | `sudo apt install pipx lowdown` |
| Arch | `sudo pacman -S python-pipx lowdown` |
| Fedora | `sudo dnf install pipx lowdown` |
| NetBSD | `pkgin install pipx lowdown` |

Then `pipx install lowpress` (or `pipx install .` from a clone).

## First build

```sh
lowpress new mysite
cd mysite
lowpress
lowpress serve
```

`lowpress new` will ask you for the site title, author, and base urls.

`lowpress` generates `out/gemini/` and `out/www/`.

`lowpress serve` previews the web output at `http://localhost:8000/`.

`lowpress doctor` will check the config and dependencies.

`lowpress themes` renders the site once per every css file in `out/themes/`.

`lowpress pack` bundles the output as tarballs (adding `oldweb.tar.gz` when that's enabled and exists) for hosting a site on SourceHut Pages.

`lowpress clean` removes `out/`.

## Content

- `posts/YYYY-MM-DD-slug.md` are dated entries, listed newest first on the index.
- `pages/name.md` are undated pages. Each is automatically added to the top nav unless the page has `nav: false`.
- `draft: true` in frontmatter skips the file at build time. `posts/2026-01-02-scratchpad.md` in this demo site is a draft.
- `fixtures/` contains markdown for `lowpress themes` which aren't published.
- `assets/` contains static files copied to the root of both output folders.

## Deploy

Both output folders are static files. Copy each to its host:

```sh
rsync -avz out/www/    user@server:public_html/
rsync -avz out/gemini/ user@server:public_gemini/
```

For Netlify, build locally and deploy `out/www`:

```sh
lowpress
netlify deploy --dir=out/www --prod
```

This repo includes `netlify.toml` with `publish` set to `out/www`. For git-connected deploys, commit `out/www/` remove `out/` from `.gitignore` first. To build on Netlify instead, copy `netlify-build.sh` from the Lowpress repository, change `pip install -q .` to `pip install -q lowpress`, and add `command = "bash netlify-build.sh"` to the site's `netlify.toml`.

For SourceHut Pages, `lowpress pack` bundles each site as `dist/site.tar.gz` and `dist/capsule.tar.gz`, which `hut` can publish directly.

Site values, themes, templates, and the full frontmatter list are on the [customizing](customizing.html) page.
