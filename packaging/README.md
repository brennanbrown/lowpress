# Packaging

Files for distributing Lowpress through native package managers.
The primary install path is PyPI + `pipx`; these sit on top of it.

- `lowpress.rb`: Homebrew formula for a personal tap
  (`github.com/brennanbrown/homebrew-tap`, file at `Formula/lowpress.rb`).
  On the next release, bump `url` + `sha256` and re-pin the `pyyaml`
  resource (`brew update-python-resources` can fill that in).
- `PKGBUILD`: Arch User Registry build. Bump `pkgver`, `source`, and
  `sha256sums` on release. Publish from an AUR account with `git clone
  ssh://aur@aur.archlinux.org/lowpress.git`.
