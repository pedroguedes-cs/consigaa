# consigaa

A Claude Desktop extension that lets UFRN Discentes ask about their own academic life in SIGAA. It runs on the student's computer and only reads. What v1 does and why lives in [docs/v1-plan.md](docs/v1-plan.md).

## Layout

- `mcp/`: the extension. Python project with its tests and the SIGAA recording tools. This folder is what gets packaged as the `.mcpb`.
- `web/`: the landing page (not created yet).
- `docs/`: plan, ADRs, recording guide. Shared docs stay at the root.

Run the tests from `mcp/` with `uv run pytest`. CI runs them on Linux, macOS and Windows.

## Rules

- Name domain concepts with the terms in [GLOSSARY.md](GLOSSARY.md), in code, tests, issues and PRs.
- The tools Claude calls never touch HTML or HTTP. Reading SIGAA, the Regulamento, the tools and the startup file live in separate folders.
- Keep everything UFRN-specific (SIGAA address, login, page differences, Regulamento) isolated, so another Instituição can be added later.
- Real SIGAA data stays off the repo: HAR files are gitignored, and only pages that went through `sanitize_har.py` become fixtures. See [docs/recording-guide.md](docs/recording-guide.md).

## Language

- Code, comments and docs: English.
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
