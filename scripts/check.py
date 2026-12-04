"""Checks for index.html. Run after every build; exit code 1 if any check fails.

Usage:
  uv run scripts/check.py                                           # text integrity + monospace report
  uv run --with playwright scripts/check.py --browser               # also headless-browser tests
  uv run --with playwright scripts/check.py --browser --shots DIR   # also save screenshots to DIR
"""
import html
import re
import sys
from collections import Counter

from build import OUT, read_source

# Page state the browser tests compare before and after an action.
STATE = """() => { const blocks = [...document.querySelectorAll('pre.txt')];
  const wide = blocks.filter(b => b.scrollWidth > b.clientWidth + 1);
  return {wrap: document.body.classList.contains('wrap'),
          overflowProse: wide.filter(b => !b.classList.contains('art')).length,
          crumb: document.querySelector('#crumb').textContent, y: Math.round(scrollY)} }"""


def check_text(main, fail):
    """With Wrap off the page must show the original text line for line, and every source word must appear."""
    blocks = re.findall(r'<pre class="txt[^"]*"[^>]*>(.*?)</pre>', main, flags=re.S)
    # the only text added for Wrap mode is the <span class="s"> </span> joining spaces
    shown = "\n".join(html.unescape(re.sub(r"<[^>]+>", "", b.replace('<span class="s"> </span>', "")))
                      for b in blocks)
    page_lines = [line.rstrip() for line in shown.split("\n") if line.strip()]
    source = [line.rstrip() for line in read_source() if line.strip()]
    j = 0
    for line in page_lines:
        while j < len(source) and source[j] != line:
            j += 1
        if j == len(source):
            fail.append(f"text integrity: line not found in source order: {line!r}")
            break
        j += 1
    # headings are not in the <pre> blocks, so this also covers them
    page_words = Counter(re.findall(r"\w+", html.unescape(re.sub(r"<[^>]+>", " ", main))))
    missing = Counter(re.findall(r"\w+", "\n".join(source))) - page_words
    if missing:
        fail.append(f"text integrity: words missing from page: {missing.most_common(10)}")
    joins, hyphens = main.count('class="j"'), main.count('class="h"')
    print(f"text: {len(page_lines)} body lines in source order, {len(blocks)} <pre> blocks, "
          f"{joins} Wrap joins, {hyphens} hyphen joins")


def monospace_report(main):
    """Print which sections keep whole blocks (.art) or single lines (.l.m) in the monospace font."""
    path = ["", "", "", ""]  # current heading text at levels 1 to 4
    report = {}              # "1. X > 1a. Y > 1a-I. Z" -> [art blocks, art lines, forced lines]
    token = r'<h([2-5]) id="[^"]*" class="hd l\d">(.*?)</h\1>|<pre class="txt art"[^>]*>(.*?)</pre>|class="l m"'
    for m in re.finditer(token, main, flags=re.S):
        if m.group(1):
            level = int(m.group(1)) - 2
            path[level:] = [html.unescape(m.group(2))] + [""] * (3 - level)
            continue
        counts = report.setdefault(" > ".join(p for p in path[:3] if p), [0, 0, 0])
        if m.group(3) is not None:
            counts[0] += 1
            counts[1] += m.group(3).count("\n") + 1
        else:
            counts[2] += 1
    print("monospace (blocks, lines, forced single lines):")
    for key, (blocks, lines, forced) in report.items():
        print(f"  {blocks:3} {lines:5} {forced:4}  {key}")


def check_in_browser(browser, page, width, height, shots, fail):
    """Load the page into a sandboxed srcdoc iframe, like the claude.ai preview, and exercise the UI."""
    tab = browser.new_page(viewport={"width": width, "height": height})
    errors = []

    def on_console(msg):
        if msg.type == "error":
            errors.append(msg.text)

    tab.on("pageerror", lambda e: errors.append(str(e)))
    tab.on("console", on_console)
    tab.set_content('<style>body{margin:0}</style><iframe id=f sandbox="allow-scripts" '
                    f'style="border:0;width:{width}px;height:{height}px"></iframe>')
    tab.eval_on_selector("#f", "(f, doc) => f.srcdoc = doc", page)
    tab.wait_for_timeout(1500)
    frame = tab.frames[1]
    size = f"{width}x{height}"

    # defaults
    state = frame.evaluate(STATE)
    if not state["wrap"]:
        fail.append(f"{size}: Wrap should be on by default")
    if state["overflowProse"]:
        fail.append(f"{size}: {state['overflowProse']} prose blocks overflow with Wrap on")
    font = frame.evaluate("getComputedStyle(document.querySelector('main')).fontSize")
    max_width = frame.evaluate("getComputedStyle(document.querySelector('main')).maxWidth")
    prop = frame.evaluate("document.querySelector('main').classList.contains('prop')")
    if font != "18px" or max_width != "960px" or not prop:
        fail.append(f"{size}: defaults wrong (font {font}, max-width {max_width}, proportional {prop})")

    # the Appendices menu is long enough to hit the cap of 92% of the screen height
    frame.evaluate("[...document.querySelectorAll('.tab')].find(t => t.textContent.includes('Appendices')).click()")
    frame.wait_for_timeout(200)
    menu_height = frame.evaluate("document.querySelector('#menu').getBoundingClientRect().height")
    if abs(menu_height / height - 0.92) > 0.005:
        fail.append(f"{size}: Appendices menu is {100 * menu_height / height:.1f}% of screen height, expected 92%")
    if shots and width == 1280:
        tab.screenshot(path=f"{shots}/menu.png")

    # a jump from the menu must update the breadcrumb
    frame.click('#menu a:has-text("5b-I.")')
    frame.wait_for_timeout(300)
    if "5b-I" not in frame.inner_text("#crumb"):
        fail.append(f"{size}: breadcrumb did not follow menu jump ({frame.inner_text('#crumb')!r})")

    # Wrap off and back on must keep the reading position
    frame.evaluate("scrollBy(0, 1500)")
    frame.wait_for_timeout(200)
    before = frame.evaluate(STATE)
    frame.click("#wrap-btn")
    frame.wait_for_timeout(300)
    frame.click("#wrap-btn")
    frame.wait_for_timeout(300)
    after = frame.evaluate(STATE)
    if abs(before["y"] - after["y"]) > 4 or before["crumb"] != after["crumb"]:
        fail.append(f"{size}: Wrap round trip moved the page ({before} -> {after})")

    # settings popup, then find
    frame.click("#settings-btn")
    frame.wait_for_timeout(150)
    if not frame.evaluate("document.querySelector('#settings').classList.contains('show')"):
        fail.append(f"{size}: settings popup did not open")
    frame.click("#settings-ok")
    frame.fill("#find", "Shishido")
    frame.wait_for_timeout(600)
    count = frame.inner_text("#count")
    if not re.match(r"\d+/\d+", count):
        fail.append(f"{size}: find returned {count!r}")
    if shots:
        tab.screenshot(path=f"{shots}/find_{size}.png")

    if errors:
        fail.append(f"{size}: page errors {errors}")
    print(f"browser {size}: menu {100 * menu_height / height:.1f}%, find {count}")
    tab.close()


def browser_tests(page, shots, fail):
    from playwright.sync_api import sync_playwright  # only these tests need Playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in [(1280, 800), (1920, 1080), (390, 844)]:
            check_in_browser(browser, page, width, height, shots, fail)
        browser.close()


def main():
    fail = []
    page = OUT.read_text(encoding="utf-8")
    main_html = re.search(r'<main id="main"[^>]*>(.*)</main>', page, flags=re.S).group(1)
    check_text(main_html, fail)
    monospace_report(main_html)
    if "--browser" in sys.argv:
        shots = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
        browser_tests(page, shots, fail)
    if fail:
        print("\nFAILED:\n  " + "\n  ".join(fail))
        sys.exit(1)
    print("\nall checks passed")


if __name__ == "__main__":
    main()
