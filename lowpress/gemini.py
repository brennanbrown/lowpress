import shutil

from .convert import to_gemtext
from .core import ASSETS, collect_tags, find_page, render, tag_slug
from .feed import write_atom


def gmi_footer(cfg, parent_href=None, parent_label=None, home="index.gmi"):
    p = (render("gem/pages.gmi", "parent_link", HREF=parent_href,
                LABEL=parent_label) + "\n") if parent_href else ""
    return render("gem/pages.gmi", "footer", PARENT=p, TITLE=cfg["title"],
                  HOME=home) + "\n"

def write_gemini(posts, cfg, folder, pages=None):
    pages = pages or []
    folder.mkdir(parents=True, exist_ok=True)
    if ASSETS.is_dir():
        shutil.copytree(ASSETS, folder, dirs_exist_ok=True)
    (folder / "robots.txt").write_text(render("gem/feeds.txt", "robots") + "\n")
    emoji = cfg.get("favicon_emoji")
    if emoji and not (folder / "favicon.txt").exists():
        (folder / "favicon.txt").write_text(str(emoji) + "\n")

    gemlog = (posts and (folder / "gemlog")) or None
    if gemlog:
        gemlog.mkdir(exist_ok=True)
    for p in posts:
        tag_block = "".join(
            render("gem/post.gmi", "tag_link", SLUG=tag_slug(t), TAG=t) + "\n" for t in p.tags)
        tag_block = tag_block + "\n" if tag_block else "\n"
        body = render("gem/post.gmi", "post", TITLE=p.title, DATE=p.date,
                      TAG_LINKS=tag_block,
                      BODY=to_gemtext(p.body, cfg["gemini_link_mode"]))
        (gemlog / f"{p.name}.gmi").write_text(
            body + gmi_footer(cfg, "index.gmi", "Back to gemlog",
                              home="../index.gmi"))

    rels = {pg["name"]: pg["rel"] for pg in pages}
    titles = {pg["name"]: pg["title"] for pg in pages}
    home = find_page(pages, "index")
    for pg in pages:
        if pg["name"] == "index":
            continue
        body = render("gem/pages.gmi", "page", TITLE=pg["title"],
                      BODY=to_gemtext(pg["body"], cfg["gemini_link_mode"]))
        parent = pg.get("parent")
        out = folder / f"{pg['rel']}.gmi"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            body + gmi_footer(
                cfg, f"{rels[parent]}.gmi" if parent in rels else None,
                titles.get(parent, parent),
                home="../" * pg["rel"].count("/") + "index.gmi"))

    if home:
        index = (render("gem/pages.gmi", "page", TITLE=home["title"],
                        BODY=to_gemtext(home["body"], cfg["gemini_link_mode"]))
                 + gmi_footer(cfg))
    else:
        intro = f"\n{cfg['intro']}\n" if cfg["intro"] else ""
        post_links = "\n" + "".join(
            render("gem/post.gmi", "post_item", NAME=f"gemlog/{p.name}",
                   DATE=p.date, TITLE=p.title) + "\n"
            for p in posts) if posts else ""
        page_links = ""
        if pages:
            items = "".join(
                render("gem/pages.gmi", "page_item", NAME=pg["rel"], TITLE=pg["title"]) + "\n"
                for pg in pages if pg["name"] != "index")
            page_links = render("gem/pages.gmi", "page_list", ITEMS=items) + "\n" if items else ""
        links = render("gem/pages.gmi", "links") + "\n" if posts else ""
        index = render("gem/pages.gmi", "index", TITLE=cfg["title"], INTRO=intro,
                       POSTS=post_links, PAGES=page_links, LINKS=links) + "\n"
    (folder / "index.gmi").write_text(index)

    if gemlog:
        items = "".join(
            render("gem/post.gmi", "post_item", NAME=p.name, DATE=p.date,
                   TITLE=p.title) + "\n" for p in posts)
        (gemlog / "index.gmi").write_text(
            render("gem/pages.gmi", "gemlog", TITLE="gemlog", ITEMS=items)
            + gmi_footer(cfg, home="../index.gmi"))

    tags = collect_tags(posts)
    items = "".join(
        render("gem/tags.gmi", "tag_item", SLUG=tag_slug(tag), TAG=tag,
               COUNT=len(tags[tag])) + "\n"
        for tag in sorted(tags))
    (folder / "tags.gmi").write_text(
        render("gem/tags.gmi", "tags", TITLE=cfg["title"], ITEMS=items,
               FOOTER=gmi_footer(cfg)))
    for tag, tagged in tags.items():
        items = "".join(
            render("gem/post.gmi", "post_item", NAME=f"gemlog/{p.name}",
                   DATE=p.date, TITLE=p.title) + "\n"
            for p in tagged)
        (folder / f"tag-{tag_slug(tag)}.gmi").write_text(
            render("gem/tags.gmi", "tag", TAG=tag, ITEMS=items, TITLE=cfg["title"]) + "\n")

    write_atom(posts, cfg, folder, cfg["gemini_base"])
