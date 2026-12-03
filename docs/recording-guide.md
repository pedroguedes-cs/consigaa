# Recording SIGAA

How the maintainer captures SIGAA pages to build consigaa's parsers and test fixtures, without publishing a password or anyone's personal data. Vocabulary follows [GLOSSARY.md](../GLOSSARY.md).

## What to record

Record one HAR file per path, named after it (`login.har`, `portal.har`, ...). Each path starts from the student portal ("Portal do Discente") unless it says otherwise.

| File | Path in SIGAA |
|---|---|
| `login.har` | Start logged out, open `https://sigaa.ufrn.br/sigaa/verTelaLogin.do`, sign in and wait for the student portal. The login goes through `autenticacao.ufrn.br`. |
| `portal.har` | Reload the student portal (`F5`). |
| `class.har` | Click a Class in "Turmas do Semestre" and wait for its main page. |
| `attendance.har` | Inside a Class: Alunos > Frequência. |
| `grades.har` | Inside a Class: Alunos > Ver Notas. |
| `announcements.har` | Inside a Class: Turma > Notícias, then open 1 Announcement. |
| `enrollment.har` | Ensino > Emitir Atestado de Matrícula. |
| `calendar.har` | Anything that looks like a calendar. In the portal: "Calendário Acadêmico de Graduação" and the dates in "Minhas atividades". Inside a Class: Atividades > Avaliações, Atividades > Tarefas and Turma > Plano de Curso. |

Repeat `class`, `attendance`, `grades` and `announcements` for a second Class if one of them looks different (for example, a Class with no grades yet).

## How to record

1. Open Chrome, open DevTools (`Cmd + Option + I` on macOS, `F12` on Windows) and go to the **Network** tab.
2. Check **Preserve log** and **Disable cache**, and keep the type filter on **All**.
3. Clear the log (⊘) and make sure recording is on (red dot).
4. Walk through the path slowly, letting each page finish loading.
5. Stop recording and export with the download icon (↓). Prefer **Export HAR (sanitized)** when Chrome offers it.
6. Save the file outside the repository, for example in `~/Downloads/`. `.har` files are ignored by git anyway.

A raw HAR holds your real name, matrícula and grades, and `login.har` also holds your password. Never share a raw HAR. Only the sanitizer's output gets published.

## Sanitizing

Both scripts live in [`mcp/recording/`](../mcp/recording/) and run from the `mcp/` folder.

```bash
cd mcp
```

```bash
uv run python recording/sanitize_har.py ~/Downloads/portal.har --out tests/fixtures/sigaa/portal
```

The output folder (`mcp/tests/fixtures/sigaa/portal` here) gets one HTML file per SIGAA page and a `manifest.json` with the request behind each page (method, URL and form fields, with secrets redacted). The sanitizer names each page after its SIGAA address (`00-portais-discente-discente.html`). Before committing, rename each one after what it shows (`list.html`, `opened.html`) and update its `file` in `manifest.json`.

What the sanitizer does:

- Keeps only HTML pages from `sigaa.ufrn.br`. Images, scripts, analytics and the sign-in host are dropped.
- Drops cookies and headers, redacts passwords, CAS tickets and URL tokens, and strips `jsessionid` from links.
- Replaces names, logins, e-mails, matrículas, user ids, grades and índices (IRA, MC...) with fake values. A name found in one place is replaced everywhere, including SIGAA's short form (`ANA MARIA S. L. DE MELO`) and first names written in free text.
- Refuses to write anything if a real value it found is still in the output.

The same real name always becomes the same fake name, across pages and across runs, because the real-to-fake map is saved in `~/.consigaa/anon-map.json`. That file holds real data: keep it on your computer.

The sanitizer finds people by where SIGAA puts them (the "Nome" column, "Enviada por:", "Cadastrado por:", the orientador, forum authors, the Teachers on the enrollment certificate). It also replaces the certificate's verification code. Before committing, open the pages and look for anything it missed. If a name slipped through, run it again with `--name "FULL NAME"` (repeatable). Attendance is kept as recorded.

## Measuring how long a session lasts

```bash
SIGAA_USER=your.login SIGAA_PASSWORD='your password' uv run python recording/measure_session.py
```

It logs in, stays idle for growing intervals (5, 10, 15, 20, 30, 45, 60, 90, 120, 180 and 240 minutes) and checks the portal after each one. When the session dies, it logs in again and narrows the gap down to 5 minutes. It can take several hours, so leave the terminal open. Use `--waits 10 20 40` to try other intervals.

The credentials stay in the environment of that terminal. The script refuses to run in CI.
