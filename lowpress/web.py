import html
import posixpath
import shutil

from .convert import to_html_fragment
from .core import ASSETS, collect_tags, render, tag_slug
from .feed import write_atom


def nav_html(cfg, prefix, pages):
    items = "".join(
        render("web/shell.html", "nav_item", HREF=f"{prefix}{pg['rel']}.html",
               LABEL=html.escape(pg["title"]))
        for pg in pages if pg.get("nav", True) and pg["name"] != "index")
    return render("web/shell.html", "nav", PREFIX=prefix, PAGES=items)

def tag_link(t, prefix):
    return render("web/post.html", "tag_link", HREF=f"{prefix}tags/{tag_slug(t)}.html",
                  TAG=html.escape(t))

def meta_html(p):
    tags = ""
    if p.tags:
        sep = render("web/post.html", "tag_sep")
        tags = render("web/post.html", "tag_list", TAGS=sep.join(tag_link(t, "../") for t in p.tags))
    return render("web/post.html", "meta", DATE=p.date, TAGS=tags)

def back_html(href, label):
    return render("web/pages.html", "back", HREF=href, LABEL=html.escape(label))

def post_item_html(p, prefix):
    return render("web/pages.html", "post_item", DATE=p.date,
                  HREF=f"{prefix}posts/{p.name}.html", TITLE=html.escape(p.title))

def sitemap_html(cfg, prefix, pages, tags):
    kids = {}
    for pg in pages:
        if pg.get("parent"):
            kids.setdefault(pg["parent"], []).append(pg)
    def item(href, title, sub=""):
        return render("web/pages.html", "sitemap_item", HREF=href, TITLE=html.escape(title), SUB=sub)
    items = [item(f"{prefix}index.html", "home")]
    for pg in pages:
        if pg.get("parent") or pg["name"] == "index":
            continue
        sub = ""
        if pg["name"] in kids:
            sub = "\n" + render("web/pages.html", "sitemap_list", ITEMS="".join(
                item(f"{prefix}{c['rel']}.html", c["title"])
                for c in kids[pg["name"]]))
        items.append(item(f"{prefix}{pg['rel']}.html", pg["title"], sub))
    tsub = ""
    if tags:
        tsub = "\n" + render("web/pages.html", "sitemap_list", ITEMS="".join(
            item(f"{prefix}tags/{tag_slug(t)}.html", t) for t in sorted(tags)))
    items.append(item(f"{prefix}tags/index.html", "Tags", tsub))
    items.append(item(f"{prefix}atom.xml", "feed"))
    return render("web/pages.html", "sitemap_list", ITEMS="\n".join(items))

def shell_html(cfg, title, body, desc="", extra_head="", prefix="", css="", pages=None,
               tags=None, path="", og_type="website", favicon="", og_image=""):
    site_title = html.escape(cfg['title'])
    esc_title = html.escape(title)
    base = cfg["https_base"].rstrip("/")
    og_img = (render("web/shell.html", "og_image", URL=html.escape(f"{base}/{og_image}", quote=True))
              if og_image else "")
    fav = render("web/shell.html", "favicon", HREF=f"{prefix}{favicon}") if favicon else ""
    return render("web/shell.html", "shell",
        TITLE=esc_title if esc_title == site_title else esc_title + " — " + site_title,
        SITE_TITLE=site_title,
        DESC=html.escape(desc or cfg['intro'] or cfg['title']),
        PREFIX=prefix,
        EXTRA_HEAD=extra_head,
        CSS=css,
        NAV=nav_html(cfg, prefix, pages or []),
        BODY=body,
        AUTHOR=html.escape(cfg['author']),
        CODE_LICENSE=html.escape(cfg['code_license']),
        CODE_LICENSE_URL=html.escape(cfg['code_license_url'], quote=True),
        WRITING_LICENSE=html.escape(cfg['writing_license']),
        WRITING_LICENSE_URL=html.escape(cfg['writing_license_url'], quote=True),
        OG_TYPE=og_type,
        OG_URL=html.escape(f"{base}/{path}", quote=True),
        CARD="summary_large_image" if og_image else "summary",
        OG_IMAGE=og_img,
        FAVICON=fav) + "\n"

def write_html(posts, cfg, tree, css="", pages=None):
    pages = pages or []
    tree.mkdir(parents=True, exist_ok=True)
    (tree / "posts").mkdir(exist_ok=True)
    (tree / "tags").mkdir(exist_ok=True)
    tags = collect_tags(posts)

    if ASSETS.is_dir():
        shutil.copytree(ASSETS, tree, dirs_exist_ok=True)
    favicon = ""
    for ext in ("svg", "png", "ico"):
        if (tree / f"favicon.{ext}").exists():
            favicon = f"favicon.{ext}"
            break
    og_image = ""
    if cfg.get("og_image"):
        if (tree / cfg["og_image"]).exists():
            og_image = cfg["og_image"]
        else:
            print(f"warning: og_image {cfg['og_image']} not found in assets/")

    for p in posts:
        body = render("web/post.html", "post", TITLE=html.escape(p.title),
                      META=meta_html(p), BODY=to_html_fragment(p.body))
        (tree / "posts" / f"{p.name}.html").write_text(
            shell_html(cfg, p.title, body, desc=p.title, prefix="../", css=css,
                       pages=pages, tags=tags, path=f"posts/{p.name}.html",
                       og_type="article", favicon=favicon, og_image=og_image))

    titles = {pg["name"]: pg["title"] for pg in pages}
    rels = {pg["name"]: pg["rel"] for pg in pages}
    home = next((pg for pg in pages if pg["name"] == "index"), None)
    for pg in pages:
        if pg["name"] == "index":
            continue
        parent = pg.get("parent")
        depth = pg["rel"].count("/")
        prefix = "../" * depth
        if parent and parent in rels:
            back = back_html(
                posixpath.relpath(rels[parent] + ".html",
                                  posixpath.dirname(pg["rel"]) or "."),
                titles[parent])
        else:
            back = back_html(
                posixpath.relpath("index.html",
                                  posixpath.dirname(pg["rel"]) or "."),
                "home")
        body = render("web/pages.html", "page", TITLE=html.escape(pg["title"]),
                      BODY=to_html_fragment(pg["body"]), BACK=back)
        out = tree / f"{pg['rel']}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            shell_html(cfg, pg["title"], body, desc=pg["title"], prefix=prefix,
                       css=css, pages=pages, tags=tags, path=f"{pg['rel']}.html",
                       favicon=favicon, og_image=og_image))

    if home:
        body = render("web/pages.html", "page", TITLE=html.escape(home["title"]),
                      BODY=to_html_fragment(home["body"]), BACK="")
        index_title = home["title"]
    else:
        items = "\n".join(post_item_html(p, "") for p in posts)
        listing = render("web/pages.html", "post_list", ITEMS=items) if posts else ""
        intro = render("web/pages.html", "intro", TEXT=html.escape(cfg["intro"])) + "\n" if cfg["intro"] else ""
        body = render("web/pages.html", "index", TITLE=html.escape(cfg["title"]),
                      INTRO=intro, LISTING=listing)
        index_title = cfg["title"]
    (tree / "index.html").write_text(shell_html(
        cfg, index_title, body, css=css, pages=pages, tags=tags,
        favicon=favicon, og_image=og_image))

    (tree / "sitemap.html").write_text(shell_html(
        cfg, "Sitemap",
        render("web/pages.html", "sitemap_page", SITEMAP=sitemap_html(cfg, "", pages, tags)),
        css=css, pages=pages, tags=tags, path="sitemap.html",
        favicon=favicon, og_image=og_image))

    rows = "\n".join(
        render("web/pages.html", "tag_item", HREF=f"{tag_slug(t)}.html", TAG=html.escape(t),
               COUNT=len(tags[t]))
        for t in sorted(tags))
    (tree / "tags" / "index.html").write_text(
        shell_html(cfg, "Tags", render("web/pages.html", "tags", ITEMS=rows),
                   prefix="../", css=css, pages=pages, tags=tags,
                   path="tags/index.html", favicon=favicon, og_image=og_image))
    for tag, tagged in tags.items():
        items = "\n".join(post_item_html(p, "../") for p in tagged)
        (tree / "tags" / f"{tag_slug(tag)}.html").write_text(
            shell_html(cfg, f"Tag: {tag}",
                       render("web/pages.html", "tag", TAG=html.escape(tag), ITEMS=items),
                       prefix="../", css=css, pages=pages, tags=tags,
                       path=f"tags/{tag_slug(tag)}.html",
                       favicon=favicon, og_image=og_image))

    write_atom(posts, cfg, tree, cfg["https_base"])
    write_crawler_files(posts, cfg, tree, pages)

def write_crawler_files(posts, cfg, tree, pages=None):
    pages = pages or []
    base = cfg["https_base"].rstrip("/") + "/"
    (tree / "robots.txt").write_text(render("web/feeds.txt", "robots", BASE=base) + "\n")
    urls = [("", None), ("sitemap.html", None), ("tags/index.html", None)]
    urls += [(f"{pg['rel']}.html", None) for pg in pages if pg["name"] != "index"]
    urls += [(f"posts/{p.name}.html", p.date) for p in posts]
    urls += [(f"tags/{tag_slug(t)}.html", None) for t in collect_tags(posts)]
    entries = []
    for loc, lastmod in urls:
        lm = render("web/feeds.txt", "sitemap_lastmod", DATE=lastmod) if lastmod else ""
        entries.append(render("web/feeds.txt", "sitemap_url",
                              LOC=html.escape(base + loc), LASTMOD=lm))
    (tree / "sitemap.xml").write_text(
        render("web/feeds.txt", "sitemap_xml", ENTRIES="\n".join(entries)) + "\n")
