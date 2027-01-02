import html
from datetime import datetime, timezone
from functools import cache

from .convert import to_html_fragment
from .core import render


@cache
def _esc_content(body):
    return html.escape(to_html_fragment(body))


def write_atom(posts, cfg, folder, base):
    base = base.rstrip("/") + "/"
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = []
    for p in posts:
        url = base + (f"gemlog/{p.name}.gmi" if base.startswith("gemini:")
                      else f"posts/{p.name}.html")
        entries.append(render("web/feeds.txt", "atom_entry",
                              TITLE=html.escape(p.title),
                              URL=html.escape(url),
                              DATE=p.date,
                              CONTENT=_esc_content(p.body)))
    author = (render("web/feeds.txt", "atom_author",
                     AUTHOR=html.escape(cfg["author"])) + "\n"
              if cfg["author"] else "")
    (folder / "atom.xml").write_text(
        render("web/feeds.txt", "atom_xml",
               TITLE=html.escape(cfg["title"]),
               BASE=html.escape(base),
               UPDATED=updated,
               AUTHOR=author,
               ENTRIES="\n".join(entries)) + "\n")
