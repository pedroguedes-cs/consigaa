# consigaa

A Claude Desktop extension that lets UFRN Students ask about their own academic life in SIGAA. It runs on the student's computer and only reads. What v1 does and why lives in [docs/v1-plan.md](docs/v1-plan.md).

## Layout

- `mcp/`: the extension. Python project with its tests and the SIGAA recording tools. This folder is what gets packaged as the `.mcpb`.
- `web/`: the landing page. Astro with React and Tailwind, built to static HTML that ships no JavaScript. Components come from shadcn/ui.
- `docs/`: plan, ADRs, recording guide, design system. Shared docs stay at the root.

Run the tests from `mcp/` with `uv run pytest`. CI runs them on Linux, macOS and Windows.

Run the site from `web/` with `npm run dev`. `npm run check` and `npm run build` are what CI runs, on Linux, for changes under `web/`.

## Rules

- Name domain concepts with the terms in [GLOSSARY.md](GLOSSARY.md), in code, tests, issues and PRs.
- Code lives in `mcp/src/modules/`, one folder per subject (`classes/`, then `attendance/`, `grades/`...). Each module has `model.py` (the glossary terms), `scraper.py` (fetches SIGAA's pages and pulls the data out of their HTML) and `tool.py` (what Claude calls). `mcp/src/sigaa/` is the connection they all share: the session, the sign-in, the errors and SIGAA's dates and times (`clock.py`, Natal time). `mcp/src/ufrn/` is the Institution: its Regulations, as pure calculations (`regulations.py`). `mcp/src/updates/` checks GitHub for a newer release and adds the warning to tool answers. `mcp/src/manifest.py` reads the name and version from `mcp/manifest.json`. The site writes the name again in `web/src/config/site.ts`, and a test checks that both match. The startup file is `mcp/src/server.py`.
- A `tool.py` never imports `httpx` or `bs4`: HTML and HTTP stay in the `scraper.py` next to it. `tests/test_modules.py` checks this.
- The site's look comes from the tokens in `web/src/styles/global.css`. Use them, not raw colors or sizes, and follow their rules in [docs/design-system.md](docs/design-system.md).
- Real SIGAA data stays off the repo: HAR files are gitignored, and only pages that went through `sanitize_har.py` become fixtures. See [docs/recording-guide.md](docs/recording-guide.md).

## Language

- Code, comments and docs: English.
- Text the Student reads in Claude Desktop is pt-BR: the manifest's descriptions and install-screen fields, and tool titles. So is the landing page's text.
- Issues and PRs: section headings in English, as the templates define them, and the text in pt-BR.
- PR titles and commits: conventional commits (`feat(mcp): ...`, `docs: ...`).

## Agent skills

The project's skills come from the `mattpocock-skills` plugin, enabled in `.claude/settings.json`.

### Issue tracker

Issues and specs live in this repo's GitHub Issues, handled with `gh`. See `docs/agents/issue-tracker.md`.

### Triage labels

The 5 default triage labels, with the same names as the skills use. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and `docs/adr/` at the root. See `docs/agents/domain.md`.
