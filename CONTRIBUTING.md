# Contributing

Issues and pull requests are welcome. Keep them small: one fix or one feature each.

## Bugs

Include the `lowpress` version (`pipx list`), your `site.yaml`, and the command that failed. If a build emits wrong html or gemtext, name the file under `out/` and what it should have been.

## Development setup

```sh
git clone <repo-url>
cd lowpress
pipx install --editable .
```

`lowdown` is required for builds: `brew install lowdown` (macOS), `apt install lowdown` (Debian), `pkgin install lowdown` (NetBSD/pubnix).

Check a change by building the bundled site:

```sh
lowpress new /tmp/site && cd /tmp/site && lowpress
```

`out/www/` and `out/gemini/` hold the rendered output. `lowpress themes`, `lowpress serve`, and `lowpress clean` should also run without errors.

Run the checks before a pull request:

```sh
pip install -e .[test]
python -m pytest tests/ -q   # lowdown-gated tests skip if it's missing
ruff check .
```

## Project rules

- Perferred no comments or docstrings in code.
    - The bundled site is meant to be documentation, and user-facing behavior is explained in `lowpress/skel/pages/` and `lowpress/skel/posts/`, not in source.
- Markup is placed in `lowpress/skel/templates/` (`web/` for html and feeds, `gem/` for gemtext) as `==` sections with `{{TOKEN}}` placeholders, not in python f-strings.
- User-visible copy belongs in `lowpress/skel` and not in code.
- `pyyaml` is the only runtime dependency and `lowdown` the only external tool. Do not add dependencies.
