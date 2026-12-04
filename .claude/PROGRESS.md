# PROGRESS

Session handoff for this project. Written by `/wrapup`; auto-loaded into context at session start.
Covers the work after `ffbba47`; earlier handoffs: `git log --follow -p -- .claude/PROGRESS.md`.

## What we did
- Added three Appendices shortcut tabs after 5 Appendices: b-d Side, e-h Games, and i-k Lists (`APPENDIX_TABS` and `add_appendix_tabs()` in `build.py`). Each opens the Appendices menu from 5b, 5e, or 5i to the end of section 5, always at its first row. The underline goes to the tab whose label covers the current heading. 5 Appendices itself is unchanged.
- The owner's rationale: don't make the reader scroll past 5a to reach a later appendix; scrolling further down from there is fine. The owner kept the 92% menu cap (736px on an 800px-tall window) after seeing the numbers. They turned down three alternatives: a 3- or 4-tab split sized to fit without scrolling, a non-clickable "5 Appendices" label, and one combined "5 Appendices - a Missions" tab.
- Found and fixed a bar overflow: on windows 761 to 1,132px wide, Find, ↑ ↓, and Wrap ran past the right edge. Now the breadcrumb gives up its space first, then the tab strip scrolls sideways (mouse wheel or trackpad).
- Tightened the bar: tab side padding went from 8px to 5px, and the Find match count no longer reserves 42px when empty.
- Moved the Wrap toggle from the bar into the settings popup, as a first "Text Wrapping:" row with Original and Wrap buttons. It keeps the same localStorage key (`kenzan-wrap-v2`) and default.
- `keepPlace()` now uses `elementsFromPoint`, so it sees past the settings popup. On phones the popup covered the point it reads, so every popup setting change lost the reading position.
- `check.py` gained these checks:
  - the Side menu starts at 5b
  - the underline follows the rule above
  - Side opens at its first row while 5k is being read
  - the ↓ button is never cut off
  - Original keeps the reading position
  
  It also runs at a new size, 1024×768.
- `.claude/CLAUDE.md` now covers the extra tabs, the top bar's narrow-window behavior, and the Text Wrapping setting.

## Current state
- `ffbba47` is pushed. This session's work is in a `feat:` commit followed by this handoff's commit, both on `main` and not pushed.
- `check.py --browser` passes at 1280×800, 1920×1080, 1024×768, and 390×844. The page text (`<main>`), joins (5,585 / 273), and monospace report are byte-identical to before.
- The whole bar fits without scrolling the tab strip on windows at least about 1,180px wide.

## Next steps
- Enable GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root; free plans need a public repo), then check <https://kongkrit.github.io/kenzan-faq/>.
- Ask Patrick Coffman for permission to repost the FAQ (email on line 5 of `src/faq.txt`; the address dates from 2008 and may no longer work). If he agrees, say so in README's License section.

## Open questions
- The FAQ has no license or reposting terms, and publishing it on Pages redistributes Patrick Coffman's work. The owner hasn't decided whether that's acceptable.
