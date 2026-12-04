# PROGRESS

Session handoff for this project. Written by `/wrapup`; auto-loaded into context at session start.
Covers the work after `61d7f70`; earlier handoffs: `git log --follow -p -- .claude/PROGRESS.md`.

## What we did
- Checked `src/faq.txt` for copyright, permission, or hosting terms. It has none, only the author's email on line 5 and a mention of GameFAQs. Copyright is automatic, so the text is all rights reserved by default.
- Added `LICENSE`, the standard MIT text (`Copyright (c) 2026 kongkrit`), for the code only.
- Added a `## License` section to `README.md`. It says the license covers `scripts/` and the page's HTML, CSS, and JS, and that the FAQ text is © 2008 Patrick Coffman and not covered. The README intro now links there instead of restating ownership, and the Layout table lists `LICENSE`.
- In `.claude/CLAUDE.md`, README's contents are now listed only in the "One home per fact" bullet, which also names the license section; the intro line no longer repeats the list.

## Current state
- `61d7f70` and `284b99e` are pushed. This handoff's commit is on `main`, not pushed.
- GitHub detects the repo's license as MIT (`gh api repos/{owner}/{repo}/license`).
- After the license change, `index.html` rebuilt byte-identical and `check.py --browser` passes.

## Next steps
- Enable GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root; free plans need a public repo), then check <https://kongkrit.github.io/kenzan-faq/>.
- Ask Patrick Coffman for permission to repost the FAQ (email on line 5 of `src/faq.txt`; the address dates from 2008 and may no longer work). If he agrees, say so in README's License section.

## Open questions
- The FAQ has no license or reposting terms, and publishing it on Pages redistributes Patrick Coffman's work. The owner hasn't decided whether that's acceptable.
