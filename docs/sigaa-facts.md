# What the SIGAA recordings showed

Answers to the open facts in [v1-plan.md](v1-plan.md), taken from the recordings in `mcp/tests/fixtures/sigaa/`. Recorded on 2026-12-02, semester 2026.2.

## Fixtures

Each folder is one recorded path, and each HTML file is one page SIGAA returned on it.

| File | Page |
|---|---|
| `login/sign-in-form.html` | The sign-in form on `autenticacao.ufrn.br`. |
| `login/portal.html` | The student portal reached after signing in. |
| `portal/home.html` | Student portal ("Portal do Discente"). |
| `class/home.html` | Main page of a Class. |
| `grades/table.html` | Alunos > Ver Notas. |
| `attendance/table.html` | Alunos > Frequência. |
| `announcements/list.html` | Turma > Notícias: Announcement titles and dates. |
| `announcements/opened.html` | 1 Announcement opened from the list, with title, date and text. |
| `assessments/list.html` | Atividades > Avaliações. |
| `assignments/list.html` | Atividades > Tarefas. |

All Class pages are POSTs that keep the address of the page they came from: entering a Class posts to `portais/discente/discente.jsf`, and every item of the Class menu posts to `ava/index.jsf`. Opening an Announcement posts its `id` to `ava/NoticiaTurma/listar.jsf`. Each `manifest.json` lists the form fields of the request.

## Signing in

1. `GET https://autenticacao.ufrn.br/sso-server/login?service=https://sigaa.ufrn.br/sigaa/login/cas` returns a form with `username`, `password` and the hidden fields `lt`, `execution` and `_eventId`.
2. `POST` to the same address with those fields (and `submit`) answers `302` to `sigaa.ufrn.br/sigaa/login/cas?ticket=...`.
3. SIGAA redirects through `paginaInicial.do`, `telasPosSelecaoVinculos.jsf` and `verPortalDiscente.do` until `portais/discente/discente.jsf`, the student portal.

A Student with more than one vínculo (enrollment link) probably stops at a selection page in step 3. This recording has a single vínculo.

## Where the calendar is

There is no calendar page inside SIGAA. Dates are spread across 4 places:

- **General calendar**: the portal link "Calendário Acadêmico de Graduação" opens a PDF, `https://sistemas.ufrn.br/download/sigaa/public/calendario_universitario.pdf`. It is not HTML.
- **Minhas atividades** (portal): upcoming Assignments and Assessments of all Classes, with date, time and days left. It only shows what is still ahead.
- **Assessments** (Class menu "Avaliações"): every Assessment of the Class, with date, time slot and description, for example `23/09/2026 M34 Prova 1 grafos`. The Class main page repeats them in its sidebar.
- **Assignments** (Class menu "Tarefas"): every Assignment with its delivery period, for example `de 30/11/2026 às 00h00 a 09/12/2026 às 23h59`.

A Teacher may also keep a calendar outside SIGAA, linked in the Class description (in this recording, a spreadsheet). consigaa cannot read those.

## How long a session lasts without activity

Not measured yet. It needs `mcp/tools/measure_session.py`, run with the maintainer's login (see the [recording guide](recording-guide.md#measuring-how-long-a-session-lasts)).
