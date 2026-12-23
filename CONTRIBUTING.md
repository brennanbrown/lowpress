# contributing

Issues and pull requests are welcome. Keep them small: one fix or one feature each.

## bugs

Include the `lowpress` version (`pipx list`), your `site.yaml`, and the command that failed. If a build emits wrong html or gemtext, name the file under `out/` and what it should have been.

## development setup

```sh
git clone <repo-url>
cd lowpress
pipx install --editable .
```

`lowdown` is required for builds: `brew install lowdown` (macOS), `apt install lowdown` (Debian), `pkgin install lowdown` (NetBSD/pubnix).

Check a change by building the scaffold:

```sh
lowpress new /tmp/site && cd /tmp/site && lowpress
```

`out/www/` and `out/gemini/` hold the rendered output. `lowpress themes`, `lowpress serve`, and `lowpress clean` should also run without errors.

## project rules

- No comments or docstrings in code. The scaffolded demo site is the documentation: user-facing behavior is explained in `lowpress/skel/pages/` and `lowpress/skel/posts/`, not in source.
- Markup goes in `lowpress/skel/templates/` (`web/` for html and feeds, `gem/` for gemtext) as `==` sections with `{{TOKEN}}` placeholders, not in python f-strings.
- User-visible copy belongs in the scaffold, not in code.
- `pyyaml` is the only runtime dependency and `lowdown` the only external tool. Do not add dependencies without an issue first.
