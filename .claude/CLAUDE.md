# CLAUDE.md

Guidance for Claude Code in this repository.

## What this is

A viewer for a plain-text game FAQ: the *Ryuu ga Gotoku Kenzan!* F.A.Q. / Walkthrough by Patrick Coffman (version 1.5; 14,655 lines of 80-column ASCII, about 707 KB). `scripts/build.py` turns it into one standalone HTML page, `index.html`, that is easy to read and navigate. GitHub Pages serves that page from the repo root; the owner also reads it in a desktop browser and in the claude.ai file preview. The repo started from a Claude Code template and keeps its `.claude/` setup.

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

## Layout

- `src/faq.txt` — the original FAQ (pure ASCII). Never edit its text. The download had CRLF line endings; the repo stores LF, like every text file.
- `scripts/build.py` — parses the text, builds the menu tree and the body markup, and fills the template.
- `scripts/template.html` — all CSS and JS. The build replaces `/*NAV*/null` (the menu tree as JSON) and `<!--BODY-->` (everything inside `<main>`).
- `scripts/check.py` — text-integrity check, monospace report, and headless-browser tests.
- `index.html` — build output and the deliverable (about 1.5 MB), served by GitHub Pages. Never hand-edit it; commit it together with the change that produced it.
- `.claude/settings.json` — committed settings (`model: opus`, `effortLevel: xhigh`), permission allowlist, and a `SessionStart` hook that prints `.claude/PROGRESS.md` into context. Personal overrides go in the gitignored `.claude/settings.local.json`, never here.
- `.claude/skills/wrapup/SKILL.md` — `/wrapup`: rewrites `.claude/PROGRESS.md` as a handoff for the work since the previous one (base: the last commit that touched it), then commits.
- `.claude/rules/markdown.md` — how to write README.md and docs/: which `##` sections fold, and how. Claude Code loads it by itself when working on those files.
- `.claude/PROGRESS.md` — latest session handoff only, maintained by `/wrapup`; earlier ones: `git log --follow -p -- .claude/PROGRESS.md`.
- `.gitignore`, `.gitattributes` — ignore rules; LF line endings and binary file types.
- `README.md` — human-facing overview.

## Commands

```bash
uv run scripts/build.py                                                  # writes index.html
uv run scripts/check.py                                                  # integrity + monospace report
uv run --with playwright playwright install chromium                     # one-time browser download for the tests
uv run --with playwright scripts/check.py --browser                      # adds the browser tests
uv run --with playwright scripts/check.py --browser --shots /tmp/shots   # also saves screenshots
```

The scripts need only the standard library, and `uv run --with` fetches Playwright for the browser tests, so the project has no venv. On Linux, if Chromium can't start for missing system libraries, add `--with-deps` to the install line (it runs `sudo apt`; not yet tried on Debian 13).

Run the build and `check.py --browser` after every change. Look at a screenshot for anything visual. Use natural file names here (no date stamps).

## Hard requirements (from the owner)

- One self-contained HTML file. Vanilla HTML, CSS, and JS only: no libraries, frameworks, CDNs, or web fonts.
- Dark theme, using the owner's palette exactly as written in the `:root` block of `template.html` (`--bg`, `--surface`, `--text`, `--muted`, `--line`, `--grid`, `--accent`, `--gap`, `--flag`, `--match`, `--recent`, and `--shadow`). `color-scheme` is forced to `dark`. Do not add colors outside this set.
- A thin fixed bar at the top (`--bar: 32px`) for navigation.
- **It must run inside a sandboxed `about:srcdoc` iframe** (the claude.ai preview). There, `history.replaceState` throws a SecurityError and `localStorage` may be missing or throw. Every call to either goes through `try/catch` (the `store` helper and `go()`). An uncaught error here was a reported bug.
- With Wrap off, the page must show the original text line for line. `check.py` enforces this. Never reword, fix typos in, or drop source text.

## Current behavior (all requested by the owner)

**Top bar, left to right:** brand (click = back to top), section tabs, breadcrumb, settings gear, Find box, ↑ ↓ buttons, and Wrap toggle. A 2px progress line runs along the bottom of the bar.

- **Tabs:** Contents, 1 Intro, 2 Basics, 3 Story, 4 Quick Story, 5 Appendices, 6 Extras, 7 Glossary, and 8 Thanks (short labels from `SHORT` in `build.py`). Clicking a tab opens a dropdown with the section plus its level 2, 3, and 4 headings. The per-girl sub-headings in 5d (DRINKS, FOOD, GIFTS, and so on) are left out on purpose. The tab for the current section gets an accent underline.
- **Dropdown height:** a long menu is capped at **92% of the screen height**: `max-height: min(92dvh, calc(100dvh - var(--bar) - 12px))`, with a `vh` fallback line. Short menus size to fit.
- **Breadcrumb:** shows the deepest current heading. Hover shows the full path in a tooltip.
- **Find:** case-insensitive. Needs 2 or more characters, with a 250 ms debounce. Matches are wrapped in `<mark>`, with a 5,000-match cap (`MAX_MARKS`). The count shows as "15/26". Enter = next, Shift+Enter = previous, Esc = clear, `/` = jump to the box.
- **Settings popup** (gear): affects only the content area (`main`), never the bar. Each change applies live and keeps the reading position (`keepPlace()`).

  | Setting | Default | Step | Range |
  |---|---|---|---|
  | Text size | 18px | 1px | 9 to 24px |
  | Max width | 60rem | 5rem | 30 to 125rem |
  | Font type | Proportional | n/a | Proportional or Monospace |

  Headings are sized in `em`, so they follow the text size.
- **Wrap:** on by default. It reflows hard-wrapped prose into full-width paragraphs and keeps paragraph indents and hanging indents. Toggling keeps the reading position.
- **Saved state** in localStorage (when available): `kenzan-pos` (last section), `kenzan-wrap-v2`, and `kenzan-display-v2`. **When you change a default, bump the key's version suffix**, otherwise old saved values hide the new default.
- **Links:** the original Table of Contents in the intro is turned into links to the headings.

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

- **NEVER `git commit` or `git push` on your own.** Do either only when the user's current message asks for it. Exception: `/wrapup` always commits, never pushes.
- Line endings follow `.gitattributes`: LF for all text files.
- New languages or toolchains extend `.gitignore` and `.gitattributes` — no parallel ignore files. Keep new entries consistent with existing ones.
- **Read first, edit once, check once.** Before changing anything, list every file the change touches and read them in one pass. Then make all the edits, then run whatever verifies them once. Don't loop read, edit, rerun per file. If a check fails, fix it and rerun that check.
- English prose (UI text, docs, comments, commit messages) uses the Oxford comma: "A, B, and C".
- Keep build logic in `build.py` and presentation in `template.html`. Rebuild `index.html` instead of editing it.
- After any change to parsing or to the art and join rules, rerun `check.py` and compare the monospace report and the join counts (currently 5,585 joins and 273 hyphen joins) with the previous run. Look at a screenshot of any section you touched.
- If you change a default (size, width, font, Wrap, or menu cap), update `check.py`, this file, and the localStorage key version.

## Development environment

- **Debian 13 (trixie)** with `docker` installed. Base tooling via `apt`: `git`, `gh`, `python3`, `python3-dev`, `build-essential`, `curl`, `jq`, `wget`; plus `uv` from its standalone installer into `~/.local/bin` (commands in the [README](../README.md#development-setup-debian-13)).
- **Install missing tools yourself:** `sudo apt install -y <package>` (`sudo apt update` first if not found). Use `apt` for system tools only. If the project will keep relying on a new tool, add it to the README's install command.
- **Python: use `uv` only.** Never run `pip`, `pip3`, `python3 -m pip`, `python3 -m venv`, or `pipx`; `uv pip …` is uv's own subcommand and is fine. uv handles both venvs and installs, and Debian 13 blocks system-wide `pip install` anyway (PEP 668). One venv per project:

  ```bash
  uv sync                                          # pyproject.toml project; add packages with: uv add <pkg>
  uv venv && uv pip install -r requirements.txt    # requirements.txt-only project
  uv run <cmd>                                     # run a command in the project venv
  ```
- `node`/`npm` and .NET are not used; serve static content with `python3 -m http.server`. Multi-arch Docker builds need a one-time QEMU + buildx setup (see README).
