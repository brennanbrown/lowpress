# Changelog

## 0.2.2

### Added

- Multi-arch container image published to ghcr.io on each release:
  `docker run -v "$PWD:/site" ghcr.io/brennanbrown/lowpress build` with
  `lowdown` bundled, so no local dependency.

## 0.2.1

### Added

- PyPI trusted publishing: releases now publish from GitHub Actions via
  OIDC with Sigstore provenance attestations — no API tokens.

### Fixed

- README badges carry `cacheSeconds` so GitHub's camo proxy serves fresh
  images.

## 0.2.0

### Added

- **Subdirectory pages**: `pages/guides/gemini.md` now emits
  `guides/gemini.html` and `guides/gemini.gmi`, with depth-correct
  navigation, favicon, and back links.
- **Custom home page**: `pages/index.md` overrides the generated index on
  both trees.
- **Gemlog convention**: posts publish under `gemlog/` on the capsule with
  a generated `gemlog/index.gmi` listing (customizable via the
  `== gemlog` template section).
- **`lowpress pack`**: bundles `out/` into `dist/site.tar.gz` and
  `dist/capsule.tar.gz` for SourceHut Pages and other tarball deploys.
- **`lowpress new` generates a Gemini identity**: `assets/identity.pem`
  plus a gitignored `identity.key`.
- **Capsule conventions**: `favicon_emoji` in `site.yaml` emits
  `favicon.txt`; a Gemini `robots.txt` (virtual-agent convention) and a
  `.well-known/security.txt` ship in the scaffold.
- **Lowdown version pin**: builds warn when the installed lowdown differs
  from the tested version; `lowpress doctor` reports on both.

### Changed

- Internal `.md`/`.html` links rewrite per tree (`x.md` becomes `x.html`
  on the web and `x.gmi` on the capsule) while preserving directory
  structure.
- Site templates now merge per section over the bundled defaults, so new
  template sections reach existing sites.
- Friendlier errors throughout: invalid `site.yaml`, bad frontmatter,
  missing template sections, orphaned `parent:` pages, port conflicts,
  and unreadable fixtures all report without tracebacks.

## 0.1.0

Initial release: `new`, `build`, `serve`, `themes`, `doctor`,
`consolidate`, dual HTTPS + Gemini trees, atom feeds, sitemaps, tags,
and the demo starter site.
