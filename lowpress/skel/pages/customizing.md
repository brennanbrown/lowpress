---
title: customizing
nav: false
parent: guide
---

The Lowpress configuration has four kinds of editable files:

- `site.yaml` for values
- `themes/` for css
- `templates/` for markup
- `assets/` for static files

This page is `nav: false` with `parent: guide`, so it stays out of the nav and links back to the guide.

## site.yaml

- `title`, `author`, `intro`: site identity, shown on the index page and in the footer.
- `https_base`, `gemini_base`: the deployed URL of each site, used for `atom.xml`, `robots.txt`, and `sitemap.xml`.
- `gemini_link_mode`: how `lowdown` places links in gemtext. One of `noref`, `default`, `end`.
- `theme`: which `themes/<name>.css` to use.
- `og_image`: a file in `assets/` used for `og:image` and the twitter card. 1200x630 pixels is the usual size.
- `favicon_emoji`: a single emoji written to `favicon.txt` in the gemini output, a capsule favicon convention.
- `code_license`, `code_license_url`, `writing_license`, `writing_license_url`: the footer lines.

`og:title`, `og:description`, `og:type` (`article` for posts, `website` otherwise), `og:url`, and `og:site_name` are added to every page from existing values.

## assets/

Files in `assets/` are copied to the root of both output folders.
A `favicon.svg`, `favicon.png`, or `favicon.ico` there will be used for all HTML pages.
A `favicon.txt` there overrides the `favicon_emoji` config for the capsule,
and `lowpress new` will also add a `.well-known/security.txt` to fill in.

The gemini output also has a `robots.txt` using the capsule convention
of virtual user-agents (archiver, indexer, researcher, webproxy).
It is in `templates/gem/feeds.txt`.

## Frontmatter

Posts and pages share the same keys:

- `title`: falls back to the filename slug.
- `tags: [a, b]`: builds `tags/<tag>.html` and `tag-<tag>.gmi` for each tag.
- `draft: true` (posts): skipped by builds.
- `date`: overrides the date parsed from the filename.
- `nav: false` (pages): keeps the page out of the top nav.
- `parent: name` (pages): sets the target of the back link and nests the page under `name` in the sitemap.

## themes/

`themes/<name>.css` is inlined into a `<style>` element on every HTML page. `theme:` in `site.yaml` selects one. `lowpress themes` builds the site once per css file under `out/themes/` with a picker page at `out/themes/index.html`.

## templates/

`templates/web/` contains four files:

- `shell.html` (page chrome: nav, favicon, OG tags)
- `post.html` (the post page and its meta/tag bits)
- `pages.html` (pages, index, tags, sitemap)
- `feeds.txt` (robots, sitemap.xml, atom).

`templates/gem/` contains four files: `post.gmi`, `pages.gmi`, `tags.gmi`, `feeds.txt`.

`templates/oldweb/` mirrors `web/` and renders the a HTML 4.01 site (`oldweb: true` in `site.yaml`).

Each file groups related markup as `== name` sections with `{{TOKEN}}` placeholders.
A site with no `templates/` directory builds from the defaults packaged with Lowpress.
