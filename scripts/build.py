"""Build index.html, the published page, from src/faq.txt and scripts/template.html.

Usage: uv run scripts/build.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "faq.txt"
TEMPLATE = ROOT / "scripts" / "template.html"
OUT = ROOT / "index.html"

# Menu entry and section for the text before section 1: title, notes, and the original table of contents.
TOP = {"id": "top", "t": "Title, Notes, and Contents", "l": 1, "s": "Contents", "n": "0", "c": []}
# Short tab labels for the top-level sections.
SHORT = {"1": "Intro", "2": "Basics", "3": "Story", "4": "Quick Story", "5": "Appendices",
         "6": "Extras", "7": "Glossary", "8": "Thanks"}
# Section 5's menu (81 rows) is taller than the screen, so these extra tabs open it partway down:
# each lists the subsections from the one named here to the end. {subsection id: (tab number, tab label)}
APPENDIX_TABS = {"s5b": ("b-d", "Side"), "s5e": ("e-h", "Games"), "s5i": ("i-k", "Lists")}
# Sections where rating lines like '1. ***-   +1' are forced to monospace.
MONO_LINES = {"s5d-III": re.compile(r"[123]\.\s[*-]")}
HEADING_TAG = {1: "h2", 2: "h3", 3: "h4", 4: "h5"}


def read_source():
    """The FAQ as a list of lines. Text mode reads CRLF line ends, if any, as "\\n"."""
    return SRC.read_text(encoding="ascii").split("\n")


def is_rule(line):
    """A line of 3 or more dashes: the box or underline around a heading."""
    return bool(re.fullmatch(r"-{3,}", line.strip()))


def tidy(text):
    return re.sub(r"\s{2,}", " ", text)


def indent(line):
    return len(line) - len(line.lstrip(" "))


def find_headings(lines):
    """Return {line index: (level, text)} and the set of rule lines that belong to headings."""
    headings, rules = {}, set()
    for i in range(1, len(lines) - 1):
        text = lines[i].strip()
        if not text or is_rule(lines[i]):
            continue
        above, below = is_rule(lines[i - 1]), is_rule(lines[i + 1])
        if above and below and re.match(r"^\d+[a-z]?\.\s", text):  # boxed: "N." or "Na."
            headings[i] = (1 if re.match(r"^\d+\.\s", text) else 2, text)
            rules.update({i - 1, i + 1})
        elif below and not above:  # underlined: "Na-ROMAN." or any other title
            headings[i] = (3 if re.match(r"^\d[a-z]-[IVX]+\.\s", text) else 4, text)
            rules.add(i + 1)
    return headings, rules


def build_nav(headings):
    """Give every heading an id and build the menu tree. Return (nav, {line index: id}).

    Levels 1 to 3 take their id from their number (s1, s2a, s2a-I); level 4 takes its
    enclosing heading's id plus a slug of its text.
    """
    nav, ids, used = [], {}, set()
    parents = [None, None, None]  # the latest heading at levels 1, 2, and 3
    for i in sorted(headings):
        level, text = headings[i]
        enclosing = next((p for p in reversed(parents[:level - 1]) if p), None)
        if level < 4:
            number = re.match(r"^(\d+[a-z]?(?:-[IVX]+)?)\.", text).group(1)
            base = "s" + number
        else:
            slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "h"
            base = (enclosing or TOP)["id"] + "-" + slug
        hid, k = base, 2
        while hid in used:
            hid, k = f"{base}-{k}", k + 1
        used.add(hid)
        ids[i] = hid

        node = {"id": hid, "t": tidy(text), "l": level, "c": []}
        in_5d = parents[1] is not None and parents[1]["id"] == "s5d"
        if level == 1:
            node["s"] = SHORT.get(number, tidy(text))
            node["n"] = number
            nav.append(node)
        elif not (level == 4 and in_5d):  # 5d's per-girl sub-headings (DRINKS, FOOD, ...) repeat, so they stay out
            enclosing["c"].append(node)
        if level < 4:
            parents[level - 1:] = [node] + [None] * (3 - level)
    return nav, ids


def add_appendix_tabs(nav):
    """Return the tab list: nav with APPENDIX_TABS inserted after section 5. Each tab is a copy of
    section 5, so its menu still opens with the 5. heading, but lists only the later subsections."""
    k = next(i for i, sec in enumerate(nav) if sec["n"] == "5")
    sec = nav[k]
    starts = [c["id"] for c in sec["c"]]
    extra = [{**sec, "n": n, "s": s, "c": sec["c"][starts.index(start):]}
             for start, (n, s) in APPENDIX_TABS.items()]
    return nav[:k + 1] + extra + nav[k + 1:]


def split_chunks(lines):
    """Split text at blank lines. Return [(number of blank lines before the chunk, chunk lines)]."""
    chunks, gap = [], 0
    for line in lines:
        if not line.strip():
            gap += 1
        elif gap or not chunks:
            chunks.append((gap, [line.rstrip()]))
            gap = 0
        else:
            chunks[-1][1].append(line.rstrip())
    return chunks


def is_art_line(line):
    """True for a line that looks like part of a table, map, or drawing."""
    return bool(re.search(r"\S {3,}\S", line)                                # a column gap
                or (re.match(r"^ {6,}\S", line) and len(line.strip()) < 40)  # short and deeply indented
                or (re.fullmatch(r"[\s|\\/_=+*-]+", line) and re.search(r"[|\\/]", line)))  # line drawing


def is_art_block(lines):
    """A chunk stays monospace, never reflowed, when 2 or more and at least 25% of its lines are art-like."""
    n = sum(map(is_art_line, lines))
    return n >= 2 and n >= 0.25 * len(lines)


def continues(group, line):
    """True if `line` is the hard-wrapped rest of the logical line in `group`, so Wrap mode joins them."""
    prev = group["lines"][-1]
    if re.match(r"^\s*(-|\*|\d+\.)\s", line):  # a bullet always starts a new line
        return False
    ends_sentence = re.search(r"[.!?:]['\")]*$", prev) and re.match(r"[A-Z\"(]", line.lstrip())
    if len(prev) < 68 or (len(prev) < 75 and ends_sentence):  # the previous line wasn't full
        return False
    if group["cont"] is None:  # first join: indent within 2 of the first line's
        return abs(indent(line) - group["first"]) <= 2
    return indent(line) == group["cont"]


def group_lines(lines):
    """Group physical lines into logical lines: {"first": indent, "cont": continuation indent, "lines": [...]}."""
    groups = []
    for line in lines:
        if groups and continues(groups[-1], line):
            groups[-1]["lines"].append(line)
            groups[-1]["cont"] = indent(line)
        else:
            groups.append({"first": indent(line), "cont": None, "lines": [line]})
    return groups


def line_html(line, links):
    """One physical line without its indent; a line of the original table of contents becomes a link."""
    key = tidy(line.strip())
    if key in links and re.match(r"^\s*\d", line):
        return f'<a href="#{links[key]}">{html.escape(line.strip())}</a>'
    return html.escape(line.lstrip(" "))


def render_line(group, mono, links):
    """One logical line as a <span class="l">. CLAUDE.md's Wrap markup table explains the parts."""
    lines, first = group["lines"], group["first"]
    cont = first if group["cont"] is None else group["cont"]
    props = ([f"--l:{first}"] if first else []) + ([f"--c:{cont}"] if cont else [])
    style = f' style="{";".join(props)}"' if props else ""
    out = [f'<span class="{"l m" if mono else "l"}"{style}>']
    if first:
        out.append(f'<span class="i">{" " * first}</span>')
    for line, nxt in zip(lines, lines[1:]):
        text = line_html(line, links)
        newline = f'<span class="j">\n{" " * indent(nxt)}</span>'
        if re.search(r"[a-z]-$", line) and re.match(r"[a-z]", nxt.lstrip()):
            # a word split at the line end: Wrap mode hides the hyphen and joins without a space
            out.append(text[:-1] + '<span class="h">-</span>' + newline)
        elif line.endswith("-"):  # a dash: join without a space
            out.append(text + newline)
        else:
            out.append(text + newline + '<span class="s"> </span>')
    out.append(line_html(lines[-1], links) + "</span>")
    return "".join(out)


def render_text(buf, section, toc_ids):
    """The text between two headings, as one <pre> block per chunk."""
    links = toc_ids if section == TOP["id"] else {}
    mono_rule = MONO_LINES.get(section)
    blocks = []
    for n, (gap, lines) in enumerate(split_chunks(buf)):
        style = f' style="margin-top:{1.5 * gap:g}em"' if n and gap else ""
        if is_art_block(lines):
            blocks.append(f'<pre class="txt art"{style}>' + "\n".join(map(html.escape, lines)) + "</pre>")
        else:
            rows = [render_line(g, bool(mono_rule and mono_rule.match(g["lines"][0].lstrip())), links)
                    for g in group_lines(lines)]
            blocks.append(f'<pre class="txt"{style}>' + '<span class="b">\n</span>'.join(rows) + "</pre>")
    return blocks


def render_body(lines, headings, rules, ids, toc_ids):
    """Everything inside <main>: one <section class="top"> per top-level section, the intro first."""
    out = ['<section class="top" id="sec-top">',
           f'<h2 id="top" class="hd l1">{html.escape(TOP["t"])}</h2>']
    buf, section = [], TOP["id"]  # section: id of the latest level 1 to 3 heading
    for i, line in enumerate(lines):
        if i in rules:
            continue
        if i not in headings:
            buf.append(line)
            continue
        out += render_text(buf, section, toc_ids)
        buf = []
        level, text = headings[i]
        if level == 1:
            out += ["</section>", f'<section class="top" id="sec-{ids[i]}">']
        tag = HEADING_TAG[level]
        out.append(f'<{tag} id="{ids[i]}" class="hd l{level}">{html.escape(tidy(text))}</{tag}>')
        if level < 4:
            section = ids[i]
    out += render_text(buf, section, toc_ids)
    out.append("</section>")
    return "\n".join(out)


def main():
    lines = read_source()
    headings, rules = find_headings(lines)
    nav, ids = build_nav(headings)
    toc_ids = {tidy(text): ids[i] for i, (level, text) in headings.items() if level < 4}
    body = render_body(lines, headings, rules, ids, toc_ids)
    # "<\/" keeps a "</script>" in a heading from ending the page's script element early
    nav_json = json.dumps([TOP] + add_appendix_tabs(nav), ensure_ascii=True).replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8").replace("/*NAV*/null", nav_json).replace("<!--BODY-->", body)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print("headings:", len(headings), "nav top:", len(nav) + 1, "bytes:", OUT.stat().st_size)


if __name__ == "__main__":
    main()
