# CLAUDE.md

Guidance for Claude Code in this repository. README.md, imported below, holds what both people and Claude need; this file adds what only Claude needs.

@../README.md

Besides GitHub Pages, the owner reads the page in a desktop browser and in the claude.ai file preview (hence the `about:srcdoc` requirement below). The repo started from a Claude Code template and keeps its `.claude/` setup.

## Code principles

Code is simple, minimal, easy to understand, and DRY. These come before cleverness, speculative flexibility, and personal style.

- **Simple:** use the most straightforward approach that works. No clever tricks, premature abstraction, or premature optimization.
- **Minimal:** write only what the task needs. No speculative features, unused options, or "just in case" code. Fewer lines, files, and dependencies win. Delete dead code.
- **Easy to understand:** a newcomer should follow it on first read. Clear names, small functions, shallow nesting, obvious control flow.
- **DRY:** one source of truth for each piece of logic, data, and config. Search for existing code to reuse before writing new code; never copy-paste logic. Extract it once instead.
- **When in doubt, choose the simpler option.** Before finishing, re-read your diff and cut anything that isn't needed.

## How to explain things

These rules apply to explanations to the user and to code comments, not to commit messages.

For code comments:
- Explain why and the mechanism; don't restate what the code plainly does.
- Define a term once, at its first use in the file.
- Add a worked numeric example only for non-obvious math (scaling, units, bit layouts).
- Keep comments as short as the point allows; "Simple", "Minimal", "Easy to understand", and "DRY" still apply.

Audience: someone with a BS in EE who remembers the fundamentals (circuits, signals, calculus, basic probability and statistics) but not every formula or every field's jargon. Write for a sharp engineer outside the specialty.

Goal: as simple as possible, without saying anything false.

1. Start with the plain-language answer in 1-2 sentences, then the reasoning.
2. Explain the mechanism (what causes what) in words before any math.
3. Define each technical term the first time it appears, in a short phrase. Introduce as few new terms as possible.
4. Use an equation only when it makes the point clearer than words. If you use one, define every symbol and show one worked example with real numbers.
5. Prefer a concrete numeric example over abstract notation.
6. Use an analogy (EE analogies are welcome) only if it maps accurately, and say where it breaks down.
7. When you simplify, say what you left out and when it would matter.
8. No handwaving: back each claim with a reason, a number, or a source. If the answer depends on something, say what. If unsure, say so.
9. Before sending, check: could I follow this on the first read without looking anything up? If not, rewrite it.

## Hard requirements (from the owner)

- One self-contained HTML file. Vanilla HTML, CSS, and JS only: no libraries, frameworks, CDNs, or web fonts.
- Dark theme, using the owner's palette exactly as written in the `:root` block of `template.html`: use only the colors defined there, and add none. `color-scheme` is forced to `dark`.
- A thin fixed bar at the top (`--bar: 32px`) for navigation.
- **It must run inside a sandboxed `about:srcdoc` iframe** (the claude.ai preview). There, `history.replaceState` throws a SecurityError and `localStorage` may be missing or throw. Every call to either goes through `try/catch` (the `store` helper and `go()`). An uncaught error here was a reported bug.
- With Wrap off, the page must show the original text line for line. `check.py` enforces this. Never edit `src/faq.txt`; never reword, fix typos in, or drop source text.

## Current behavior (all requested by the owner)

**Top bar, left to right:** brand (click = back to top), section tabs, breadcrumb, settings gear, Find box, and ↑ ↓ buttons. A 2px progress line runs along the bottom of the bar. When the bar is too narrow (under about 1,180px wide), the breadcrumb gives up its space first, then the tab strip scrolls sideways (mouse wheel or trackpad; its scrollbar is hidden), so the tools on the right always stay visible.

- **Tabs:** Contents, 1 Intro, 2 Basics, 3 Story, 4 Quick Story, 5 Appendices, b-d Side, e-h Games, i-k Lists, 6 Extras, 7 Glossary, and 8 Thanks (short labels from `SHORT` in `build.py`, the three extra ones from `APPENDIX_TABS`). Clicking a tab opens a dropdown with the section plus its level 2, 3, and 4 headings, scrolled to the current heading. The per-girl sub-headings in 5d (DRINKS, FOOD, GIFTS, and so on) are left out on purpose. The tab for the current section gets an accent underline.
- **Extra Appendices tabs:** the full 5 Appendices menu has 81 rows, so reaching 5b to 5k means scrolling down past 5a. b-d Side, e-h Games, and i-k Lists open the same menu (5. heading first) but starting at 5b, 5e, or 5i and running to the end of section 5. They always open at their first row, never scrolled to the current heading; scrolling down from there is fine. The underline goes to the tab whose label covers the current heading (5c → b-d Side, 5k → i-k Lists); for 5a and the 5. heading it stays on 5 Appendices.
- **Dropdown height:** a long menu is capped at **92% of the screen height**: `max-height: min(92dvh, calc(100dvh - var(--bar) - 12px))`, with a `vh` fallback line. Short menus size to fit.
- **Breadcrumb:** shows the deepest current heading. Hover shows the full path in a tooltip.
- **Find:** case-insensitive. Needs 2 or more characters, with a 250 ms debounce. Matches are wrapped in `<mark>`, with a 5,000-match cap (`MAX_MARKS`). The count shows as "15/26". Enter = next, Shift+Enter = previous, Esc = clear, `/` = jump to the box.
- **Settings popup** (gear): affects only the content area (`main`), never the bar. Each change applies live and keeps the reading position (`keepPlace()`).

  | Setting | Default | Step | Range |
  |---|---|---|---|
  | Text wrapping | Wrap | n/a | Original or Wrap |
  | Text size | 18px | 1px | 9 to 24px |
  | Max width | 60rem | 5rem | 30 to 125rem |
  | Font type | Proportional | n/a | Proportional or Monospace |

  Headings are sized in `em`, so they follow the text size.
- **Wrap** (the Text Wrapping row, first in the settings popup): on by default. It reflows hard-wrapped prose into full-width paragraphs and keeps paragraph indents and hanging indents. Original turns it off and shows the original 80-column lines. Switching keeps the reading position.
- **Saved state** in localStorage (when available): `kenzan-pos` (last section), `kenzan-wrap-v2`, and `kenzan-display-v2`.
- **Links:** the original Table of Contents in the intro is turned into links to the headings.
- **Favicon:** "K!" as an SVG data URI in the `<head>` of `template.html`. Its colors are copies of `:root`, so change them together.

## How build.py parses the text

1. **Headings:**
   - Boxed (dash line above and below) and numbered: level 1 `N.` or level 2 `Na.`.
   - Underlined (dash line below only): level 3 if it matches `Na-ROMAN.`, otherwise level 4.
   - `|WORLD MAP|` is boxed but has no number, so it stays as text.
   - IDs look like `s1`, `s2a`, and `s2a-I`. Level 4 IDs are the parent ID plus a slug.
   - Expected: 197 headings, 8 top-level sections plus Contents. The text before section 1 becomes section `top`, under the heading "Title, Notes, and Contents" (`TOP` in `build.py`).
2. **Blocks:** the text between headings is split at blank lines into chunks. Each chunk becomes a `<pre class="txt">`, and the blank-line gaps become `margin-top` in `em`.
3. **Monospace (art) blocks:** a chunk becomes `<pre class="txt art">` when at least 2 lines, and at least 25% of its lines, are art-like. A line is art-like if it has any of:
   - 3 or more spaces between two visible characters
   - 6 or more leading spaces on a short line (under 40 characters)
   - nothing but symbols, including `|`, `/`, or `\`

   Art blocks never reflow and always use the monospace font. Current result: the title, 1d syllable tables, 5b-VIII, one block in 5d-III, 5f, 5g maps, 5h shops, and 5k menus (`check.py` prints this list).
4. **Forced monospace lines:** `MONO_LINES` maps a section ID to a regex. Lines that match at their start get `class="l m"`. Currently only `s5d-III` with `[123]\.\s[*-]`: 70 matching lines, of which 67 are marked and 3 sit in an art block that is monospace anyway. The owner asked for 5d-III only. The other six 5d girls have 426 similar lines still in the proportional font.
5. **Wrap markup:** physical lines are grouped into logical lines. A line joins the one before it when the previous line is 75+ characters long, or 68+ characters and doesn't end a sentence before a capitalized line. Bullets (`-`, `*`, `N.`) never join. The indent must match the group's continuation indent; for the first join it must be within ±2 of the first line's indent.

   Markup (short class names keep the file small):

   | Element | Wrap off | Wrap on |
   |---|---|---|
   | `<span class="l" style="--l:first-indent;--c:continuation-indent">` (one logical line) | inline | block, with `padding-left` / `text-indent` in `ch` |
   | `.i` (leading spaces) | shown | hidden |
   | `.b` (newline between logical lines) | shown | hidden |
   | `.j` (newline plus indent at a join) | shown | hidden |
   | `.h` (line-end hyphen in a split word) | shown | hidden |
   | `.s` (joining space) | hidden | shown |

## Known limitations

- Joining is a best guess. A short list item that happens to fill a full line can still merge with the next line. One such case was fixed by the sentence-end rule.
- A word that really has a hyphen and was split at the hyphen (for example "single-sword") loses the hyphen in Wrap mode.
- In proportional mode with Wrap off, the original 80-column line breaks stay, so lines end unevenly.
- On phones, wide art blocks scroll sideways inside their own box.

## Conventions

- **NEVER `git commit` or `git push` on your own.** Do either only when the user's current message asks for it. `/wrapup` is the exception; its SKILL.md says what it commits.
- Line endings follow `.gitattributes`.
- New languages or toolchains extend `.gitignore` and `.gitattributes` — no parallel ignore files. Keep new entries consistent with existing ones.
- **Read first, edit once, check once.** Before changing anything, list every file the change touches and read them in one pass. Then make all the edits, then run whatever verifies them once. Don't loop read, edit, rerun per file. If a check fails, fix it and rerun that check.
- English prose (UI text, docs, comments, commit messages) uses the Oxford comma: "A, B, and C".
- Use natural file names (no date stamps).
- Keep build logic in `build.py` and presentation in `template.html`. Commit `index.html` together with the sources that produced it.
- After every change, run the build and `check.py --browser`, and look at a screenshot of anything visual you touched. After a change to parsing or to the art and join rules, also compare the monospace report and the join counts (currently 5,585 joins and 273 hyphen joins) with a run from before the change.
- If you change a default (size, width, font, Wrap, or menu cap), update `check.py` and this file, and bump the version suffix of its localStorage key; otherwise old saved values hide the new default.
- **One home per fact.** README.md holds what the project is, the commands, the layout, the dev setup, and what the license covers; this file holds the owner's requirements, behavior, parsing rules, and conventions; `.claude/skills/wrapup/SKILL.md` holds how handoffs work; config files (`settings.json`, `.gitattributes`, and `:root` in `template.html`) hold their own values. Anywhere else, link to the home instead of restating it. `.claude/PROGRESS.md` is a dated snapshot and exempt.
