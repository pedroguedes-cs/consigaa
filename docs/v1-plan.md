# consigaa v1 plan

A UFRN Student opens Claude Desktop and asks about their own academic life: "quantas faltas eu tenho em Cálculo II?", "quanto preciso na 3ª unidade?", "algum professor postou algo hoje?", "quando é a próxima avaliação?". Vocabulary follows [GLOSSARY.md](../GLOSSARY.md).

## Decided

Product:

- For Students only, read only. consigaa never changes anything in SIGAA.
- Public, open source (MIT) and unofficial, with no UFRN branding.
- Ships as a `.mcpb` file for Claude Desktop (macOS and Windows) that runs on the student's computer. No consigaa server. See [ADR 0001](adr/0001-runs-on-the-students-computer.md). This is the easiest safe path for v1, not the end state.
- The SIGAA username and password are entered in Claude Desktop's own install screen and kept in the computer's keychain.

Data:

- SIGAA is the only data source, read by replaying its web requests. No contact with UFRN and no use of `api.ufrn.br`.
- Data is fetched live when the student asks, with a short in-memory cache while Claude Desktop is open.
- Current semester only.

Questions v1 answers, each for one Class or for all of them:

- Classes of the semester.
- Attendance: absences and the limit.
- Unit grades and what the student needs to pass.
- Announcements posted by the Teacher.
- Calendar (general and per Class): important for v1. SIGAA has no calendar page; the dates come from Assessments, Assignments and the general calendar PDF. See [sigaa-facts.md](sigaa-facts.md#where-the-calendar-is).

Rules:

- consigaa's own code applies the Institution's Regulations (UFRN: Resolução 016/2023-CONSEPE). Built later in v1, not first.
- Covers only in-person undergraduate disciplines. EaD, estágio, TCC and approved/failed-only components get raw data without a calculation.

Code:

- Python, packaged as an `uv`-type `.mcpb` so Claude Desktop installs Python itself. PyInstaller binaries are the fallback.
- Official MCP Python SDK (FastMCP). No FastAPI.
- One repository, 2 top-level folders: `mcp/` holds the extension (Python project, tests and the SIGAA recording tools) and is what gets packaged as the `.mcpb`; `web/` holds the landing page. Shared docs stay at the root.
- One module per subject (Classes, Attendance, grades...), each with its model, its SIGAA reader and its tool. One rule: the tools Claude calls never touch HTML or HTTP; that stays in the module's reader.
- Everything UFRN-specific (SIGAA address, login, page differences, Regulations) stays isolated, so another Institution can be added later.
- At most once a day, consigaa checks GitHub for a newer release, and Claude mentions it in its answer.

Reverse engineering:

- Pedro records HAR files in Chrome DevTools for each student path: login, portal, one Class, Attendance, grades, Announcements, and anything that looks like a calendar. See the [recording guide](recording-guide.md).
- A local script strips the password and cookies from the HAR and anonymizes names, matrícula and grades.
- The anonymized HTML pages become test fixtures, so a SIGAA change shows up as a failing test.

## Deferred

- Landing page in pt-BR, static hosting, in `web/`. Designed with Mobbin before it's built. Content:
  - minimal SaaS-style hero with 1 clear first step;
  - 4 step sections (install Claude Desktop, download consigaa, open the file and sign in, ask);
  - a one-line password reassurance in the sign-in step;
  - Pedro's testimonial;
  - the unofficial-project notice and a source link.
- Browser extension, hosted server or UFRN's official login as the next delivery.
- Other Institutions.

## Open facts to verify before building the parts that depend on them

| Fact | How we find out |
|---|---|
| Where SIGAA shows a calendar, in general and per Class | Answered in [sigaa-facts.md](sigaa-facts.md#where-the-calendar-is) |
| How long a SIGAA session lasts without activity | Answered in [sigaa-facts.md](sigaa-facts.md#how-long-a-session-lasts-without-activity): SIGAA declares 25 minutes |
| Whether reinstalling a `.mcpb` keeps the saved username and password | First real install, see [installing.md](installing.md#reinstalling) |
| Whether `uv`-type extensions install lxml (or the chosen HTML parser) cleanly on Mac and Windows | Avoided: consigaa reads pages with Beautiful Soup's built-in `html.parser`, which is pure Python, and CI runs the tests on macOS and Windows |
