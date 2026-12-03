import re

LINK_RE = re.compile(r"!?\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
STANDALONE_LINK_RE = re.compile(r"^!?\[[^\]]*\]\([^)]*\)$")
FENCE_RE = re.compile(r"^(```|~~~)")
BLOCK_START_RE = re.compile(r"^\s*(>|[-*+] |\d+\.|#)")
EMAIL_TEXT_RE = re.compile(r"(?<![\w/@.\-])((?:[\w.+-]+)@(?:[\w-]+(?:\.[\w-]+)+))")
URL_TEXT_RE = re.compile(r"(?<![\w/=\]\)\"'.@-])((?:https?|gopher|gemini)://[^\s<>\[\]\)\"']+)")
CODE_SPAN_RE = re.compile(r"(`+[^`]*`+)")

def escape_first_dot(s):
    return s.replace(".", r"\.", 1)

def protect_autolinks(text):
    parts = CODE_SPAN_RE.split(text)
    for i, part in enumerate(parts):
        if i % 2:
            continue
        part = EMAIL_TEXT_RE.sub(
            lambda m: (lambda a, b: a + "@" + escape_first_dot(b))(*m.group(1).split("@", 1)),
            part)
        part = URL_TEXT_RE.sub(lambda m: escape_first_dot(m.group(1)), part)
        parts[i] = part
    return "".join(parts)

def consolidate_for_gemini(body):
    lines = body.split("\n")
    mask = []
    in_fence = False
    for line in lines:
        if FENCE_RE.match(line):
            mask.append(True)
            in_fence = not in_fence
        else:
            mask.append(in_fence)

    out = []
    para, links = [], []

    def flush():
        if para:
            text = "\n".join(para)

            def pull(m):
                label, url = m.group(1), m.group(2)
                if url:
                    links.append(f"[{label or 'image'}]({url})")
                return label

            text = LINK_RE.sub(pull, text)
            text = protect_autolinks(text)
            out.extend(text.split("\n"))
            for lk in links:
                out.append("")
                out.append(lk)
            del para[:], links[:]

    for line, masked in zip(lines, mask):
        if masked:
            flush()
            out.append(line)
            continue
        h = re.match(r"^(#{4,6})\s+(.*)$", line)
        if h:
            flush()
            out.append("### " + h.group(2))
            continue
        if not line.strip() or BLOCK_START_RE.match(line):
            flush()
            out.append(line)
            continue
        if STANDALONE_LINK_RE.match(line.strip()):
            flush()
            out.append(line)
            continue

        para.append(line)
    flush()
    return "\n".join(out)
