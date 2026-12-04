# Kenzan! FAQ viewer

The *Ryuu ga Gotoku Kenzan!* F.A.Q. / Walkthrough by Patrick Coffman (version 1.5, 2008), turned from 14,655 lines of 80-column plain text into one web page that is easy to read and navigate: section menus, find, reflowed paragraphs, and adjustable text size and width.

**Read it:** <https://kongkrit.github.io/kenzan-faq/>, or open `index.html` from a clone. The FAQ text is Patrick Coffman's; this repo only changes how it is displayed.

## Build and check

<details>
<summary>Build, integrity checks, browser tests</summary>
<br>

`index.html` is generated: change `scripts/` and rebuild, never the page itself. The scripts need only Python's standard library; [uv](https://docs.astral.sh/uv/) runs them and fetches Playwright for the browser tests.

```bash
uv run scripts/build.py                                # src/faq.txt + scripts/template.html -> index.html
uv run scripts/check.py                                # text integrity + monospace report
uv run --with playwright playwright install chromium   # one-time: the browser for the tests
uv run --with playwright scripts/check.py --browser    # also headless-browser tests
```

On Linux, if Chromium can't start for missing system libraries, add `--with-deps` to the install line (it runs `sudo apt`).

</details>

## Layout

<details>
<summary>Source text, scripts, built page, Claude Code setup</summary>
<br>

| Path | What it is |
|------|------------|
| `src/faq.txt` | The original FAQ text, unedited. |
| `scripts/build.py` | Parses the text and fills the template. |
| `scripts/template.html` | All CSS and JS of the page. |
| `scripts/check.py` | Text-integrity check, monospace report, and browser tests. |
| `index.html` | The built page, served by GitHub Pages. |
| `.claude/` | Claude Code settings, project instructions (`CLAUDE.md`), and the `/wrapup` session-handoff skill. |

</details>

## Development setup (Debian 13)

<details>
<summary>Base toolchain, uv, more tools, Python, Docker</summary>
<br>

`docker` is assumed installed. Base toolchain:

```bash
sudo apt install -y git gh python3 python3-dev build-essential curl jq wget time
```

`python3-dev` and `build-essential` are only needed for Python packages built from source.

`uv` is not packaged for Debian; install it with the standalone installer (needs `curl` from above; [official instructions](https://docs.astral.sh/uv/getting-started/installation/)). It puts `uv` and `uvx` in `~/.local/bin`, which Debian's default `~/.profile` adds to `PATH` on next login:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify: `git --version && gh --version && curl --version && uv --version`.

**More tools.** `sudo` is passwordless, and Claude Code may install whatever a task needs:

```bash
sudo apt update && sudo apt install -y <package>
```

Use `apt` for system tools; keep Python packages in the project venv. Add any lasting dependency to the command above.

**Python.** Use `uv` for every venv and package install, not `pip` or `python3 -m venv` (Debian 13 also blocks system-wide `pip install`, PEP 668). One venv per project:

```bash
uv sync                                          # project with a pyproject.toml; add packages with: uv add <pkg>
uv venv && uv pip install -r requirements.txt    # project with only a requirements.txt
```

For a packaged CLI, `uv tool install .` avoids managing a venv by hand.

**Docker multi-arch (optional, one-time).** Cross-building `linux/amd64` + `linux/arm64` needs QEMU and a `docker-container` builder:

```bash
docker run --privileged --rm tonistiigi/binfmt --install all
docker buildx create --name multiarch --driver docker-container --bootstrap --use
```

On Apple Silicon with OrbStack, emulation is built in, so only the second line is needed.

**Not used.** `node`/`npm` (serve static content with `python3 -m http.server`) and the .NET SDK.

</details>
