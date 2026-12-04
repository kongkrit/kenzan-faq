# PROGRESS

Session handoff for this project. Written by `/wrapup`; auto-loaded into context at session start.
Covers the work after `8ed5ad0`; earlier handoffs: `git log --follow -p -- .claude/PROGRESS.md`.

## What we did
- Ran the Debian 13 check on the dev VM: `uv run scripts/build.py` rebuilt `index.html` byte-identical to the committed one, the plain `playwright install chromium` worked without `--with-deps`, and `check.py --browser` passed with the same numbers as on Windows. The finding is recorded in README's "Build and check".
- Gave every fact in the Markdown docs a single source of truth:
  - `README.md` now holds what the project is, the commands, the layout, and the dev setup. `.claude/CLAUDE.md` imports it with `@../README.md` and keeps only the owner's requirements, behavior, parsing rules, limitations, and conventions. `.claude/skills/wrapup/SKILL.md` holds how handoffs work, and config files hold their own values.
  - Removed CLAUDE.md's "What this is", "Layout", "Commands", and "Development environment" sections, after merging their extra detail into README: the `--shots` command, a layout row per tracked file, the full `pip` ban list, and `uv run <cmd>`.
  - Merged the repeats inside CLAUDE.md: line endings, the `index.html` rule, the default-bump rule, and the after-change checks. Dropped its copies of the `settings.json` values and the palette name list.
  - Added a "One home per fact" convention that records the map.
  - The owner chose to keep the owner-requested numbers in CLAUDE.md (settings table, 250 ms, `MAX_MARKS`, join thresholds, expected counts) as the spec the code is checked against.
- Added `xxhash` (installed on the VM, 0.8.3) to README's apt install line.

## Current state
- Verified on Debian 13 (uv 0.12.18, Python 3.13.5, Chromium 159): `index.html` byte-identical, `check.py --browser` passes at 1280x800, 1920x1080, and 390x844 (5,585 joins, 273 hyphen joins, menu 92.0%, find 15/26), and the screenshots render correctly. This VM may already have had Chromium's system libraries, so a fresh trixie install is still untested.
- The `@../README.md` import works: a headless `claude -p` session with tools disabled quoted text that exists only in README.
- `8ed5ad0` is pushed. This handoff's commit is on `main`, not pushed.
- `kongkrit/kenzan-faq` is already a public repo, so `src/faq.txt` and `index.html` are already publicly visible on GitHub. GitHub Pages is still off (the Pages API returns 404).

## Next steps
- Enable GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root; free plans need a public repo), then check <https://kongkrit.github.io/kenzan-faq/>.

## Open questions
- The FAQ has no license or reposting terms, and publishing it on Pages redistributes Patrick Coffman's work. The owner hasn't decided whether that's acceptable.
