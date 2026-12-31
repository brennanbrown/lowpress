import html
from datetime import datetime, timezone

from .convert import to_html_fragment
from .core import render

def write_atom(posts, cfg, tree, base):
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
                              CONTENT=html.escape(to_html_fragment(p.body))))
    author = (render("web/feeds.txt", "atom_author",
                     AUTHOR=html.escape(cfg["author"])) + "\n"
              if cfg["author"] else "")
    (tree / "atom.xml").write_text(
        render("web/feeds.txt", "atom_xml",
               TITLE=html.escape(cfg["title"]),
               BASE=html.escape(base),
               UPDATED=updated,
               AUTHOR=author,
               ENTRIES="\n".join(entries)) + "\n")
