# packaging

Draft files for distributing Lowpress through native package managers.
The primary install path is PyPI + `pipx`; these sit on top once the
sdist is published.

- `lowpress.rb`: Homebrew formula for a personal tap
  (`github.com/brennanbrown/homebrew-tap`, file at `Formula/lowpress.rb`).
  Needs the real PyPI sdist url, its sha256, and the PyYAML resource
  url + sha256 (`brew update-python-resources` can fill that in).
- `PKGBUILD`: Arch User Registry build. Needs the real sdist url and
  sha256. Publish from an AUR account with `git clone
  ssh://aur@aur.archlinux.org/lowpress.git`.
