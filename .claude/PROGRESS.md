# PROGRESS

Session handoff for this project. Written by `/wrapup`; auto-loaded into context at session start.
Covers the work after `b35dba5`; earlier handoffs: `git log --follow -p -- .claude/PROGRESS.md`.

## What we did
- Imported the Kenzan! FAQ viewer built in a Claude web session (a zip plus its notes, handed over in `temp/`, now deleted): `src/faq.txt`, `scripts/build.py`, `scripts/check.py`, and `scripts/template.html`.
- Moved the build output from `dist/kenzan-faq.html` to a committed `index.html` at the repo root, so GitHub Pages can serve it.
- Refactored the three scripts to the Code principles in `.claude/CLAUDE.md`: named functions replace one-letter names and nested closures; `check.py` imports `OUT` and `read_source` from `build.py`; the template has readable DOM ids (`#settings`, `#find`, `#count`, and so on) and no dead CSS; `build.py` takes no CLI args and writes LF on every OS. The template now has a single `<!--BODY-->` placeholder, and `build.py` emits the intro section itself.
- Changed the intro heading label to "Title, Notes, and Contents" (Oxford comma rule).
- Merged the Claude web notes into `.claude/CLAUDE.md` (layout, commands, owner requirements, behavior, parsing rules, limitations, and conventions) and rewrote `README.md` for the project, crediting Patrick Coffman, the FAQ's author.
- Switched the commands to `uv run`; Playwright comes from `uv run --with playwright` instead of `pip`.
- Stored `src/faq.txt` with LF line endings (the download had CRLF). The user chose this over a byte-for-byte `.gitattributes` exception.

## Current state
- Verified on Windows with uv's Python 3.13. The original code reproduced the zip's HTML exactly. Against that baseline, the refactored build gives identical `<pre>` blocks (904) and an identical menu tree; the only differences are the intro label and 2 blank lines between tags. `check.py --browser` passes at 1280x800, 1920x1080, and 390x844 (5,585 joins, 273 hyphen joins, find 15/26). 3 of 4 screenshots are pixel-identical; the 4th differs only by the label. After the LF conversion, `index.html` rebuilt byte-identical and all checks still pass.
- Committed on `main`; not pushed.
- Not yet run on Debian 13. GitHub Pages is not enabled yet.

## Next steps
- On Debian 13: run `uv run scripts/build.py` and `uv run --with playwright scripts/check.py --browser`. Confirm `index.html` comes out byte-identical to the committed one, and find out whether Chromium needs `playwright install --with-deps chromium` on trixie. Then update the "not yet tried on Debian 13" note in `.claude/CLAUDE.md`.
- Enable GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root; free plans need a public repo), then check <https://kongkrit.github.io/kenzan-faq/>.

## Open questions
- The FAQ has no license or reposting terms, and publishing it on Pages redistributes Patrick Coffman's work. The owner hasn't decided whether that's acceptable.
