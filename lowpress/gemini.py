import shutil

from .convert import to_gemtext
from .core import ASSETS, collect_tags, render, tag_slug
from .feed import write_atom


def gmi_footer(cfg, parent=None):
    p = render("gem/pages.gmi", "parent_link", HREF=f"{parent}.gmi", LABEL=parent) + "\n" if parent else ""
    return render("gem/pages.gmi", "footer", PARENT=p, TITLE=cfg["title"]) + "\n"

def write_gemini(posts, cfg, tree, pages=None):
    pages = pages or []
    tree.mkdir(parents=True, exist_ok=True)
    if ASSETS.is_dir():
        shutil.copytree(ASSETS, tree, dirs_exist_ok=True)
    (tree / "robots.txt").write_text(render("gem/feeds.txt", "robots") + "\n")
    emoji = cfg.get("favicon_emoji")
    if emoji and not (tree / "favicon.txt").exists():
        (tree / "favicon.txt").write_text(str(emoji) + "\n")
    for p in posts:
        tag_block = "".join(
            render("gem/post.gmi", "tag_link", SLUG=tag_slug(t), TAG=t) + "\n" for t in p.tags)
        tag_block = tag_block + "\n" if tag_block else "\n"
        body = render("gem/post.gmi", "post", TITLE=p.title, DATE=p.date,
                      TAG_LINKS=tag_block,
                      BODY=to_gemtext(p.body, cfg["gemini_link_mode"]))
        (tree / f"{p.name}.gmi").write_text(body + gmi_footer(cfg))

    for pg in pages:
        body = render("gem/pages.gmi", "page", TITLE=pg["title"],
                      BODY=to_gemtext(pg["body"], cfg["gemini_link_mode"]))
        (tree / f"{pg['name']}.gmi").write_text(
            body + gmi_footer(cfg, parent=pg.get("parent")))

    intro = f"\n{cfg['intro']}\n" if cfg["intro"] else ""
    post_links = "\n" + "".join(
        render("gem/post.gmi", "post_item", NAME=p.name, DATE=p.date, TITLE=p.title) + "\n"
        for p in posts) if posts else ""
    page_links = ""
    if pages:
        items = "".join(
            render("gem/pages.gmi", "page_item", NAME=pg["name"], TITLE=pg["title"]) + "\n"
            for pg in pages)
        page_links = render("gem/pages.gmi", "page_list", ITEMS=items) + "\n"
    links = render("gem/pages.gmi", "links") + "\n" if posts else ""
    (tree / "index.gmi").write_text(
        render("gem/pages.gmi", "index", TITLE=cfg["title"], INTRO=intro,
               POSTS=post_links, PAGES=page_links, LINKS=links) + "\n")

    tags = collect_tags(posts)
    items = "".join(
        render("gem/tags.gmi", "tag_item", SLUG=tag_slug(tag), TAG=tag,
               COUNT=len(tags[tag])) + "\n"
        for tag in sorted(tags))
    (tree / "tags.gmi").write_text(
        render("gem/tags.gmi", "tags", TITLE=cfg["title"], ITEMS=items,
               FOOTER=gmi_footer(cfg)))
    for tag, tagged in tags.items():
        items = "".join(
            render("gem/post.gmi", "post_item", NAME=p.name, DATE=p.date, TITLE=p.title) + "\n"
            for p in tagged)
        (tree / f"tag-{tag_slug(tag)}.gmi").write_text(
            render("gem/tags.gmi", "tag", TAG=tag, ITEMS=items, TITLE=cfg["title"]) + "\n")

    write_atom(posts, cfg, tree, cfg["gemini_base"])
