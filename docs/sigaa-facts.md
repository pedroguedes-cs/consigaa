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
| `enrollment/certificate.html` | Ensino > Emitir Atestado de Matrícula, recorded on 2026-12-03. |

All Class pages are POSTs that keep the address of the page they came from: entering a Class posts to `portais/discente/discente.jsf`, and every item of the Class menu posts to `ava/index.jsf`. Opening an Announcement posts its `id` to `ava/NoticiaTurma/listar.jsf`. Each `manifest.json` lists the form fields of the request.

## Signing in

1. `GET https://autenticacao.ufrn.br/sso-server/login?service=https://sigaa.ufrn.br/sigaa/login/cas` returns a form with `username`, `password` and the hidden fields `lt`, `execution` and `_eventId`.
2. `POST` to the same address with those fields (and `submit`) answers `302` to `sigaa.ufrn.br/sigaa/login/cas?ticket=...`.
3. SIGAA redirects through `paginaInicial.do`, `telasPosSelecaoVinculos.jsf` and `verPortalDiscente.do` until `portais/discente/discente.jsf`, the student portal.

A refused sign-in was not recorded. A wrong password, a locked account and a captcha all bring the Student back to the sign-in form on `autenticacao.ufrn.br`, and the recorded form has no error message to tell them apart (its only alert is a fixed security notice). consigaa says the sign-in did not complete and points the Student to the browser to see why. Its HTTP status was not recorded either: consigaa takes any answer that lands back on `autenticacao.ufrn.br` as refused, whether it comes with 200, 401 or 403.

A Student with more than one vínculo (enrollment link) probably stops at a selection page in step 3. This recording has a single vínculo, and consigaa does not handle that page yet: it reports that the portal page changed.

## Where the calendar is

There is no calendar page inside SIGAA. Dates are spread across 4 places:

- **General calendar**: the portal link "Calendário Acadêmico de Graduação" opens a PDF, `https://sistemas.ufrn.br/download/sigaa/public/calendario_universitario.pdf`. It is not HTML.
- **Minhas atividades** (portal): upcoming Assignments and Assessments of all Classes, with date, time and days left. It only shows what is still ahead.
- **Assessments** (Class menu "Avaliações"): every Assessment of the Class, with date, time slot and description, for example `23/09/2026 M34 Prova 1 grafos`. The Class main page repeats them in its sidebar.
- **Assignments** (Class menu "Tarefas"): every Assignment with its delivery period, for example `de 30/11/2026 às 00h00 a 09/12/2026 às 23h59`.

A Teacher may also keep a calendar outside SIGAA, linked in the Class description (in this recording, a spreadsheet). consigaa cannot read those.

## How long a session lasts without activity

SIGAA declares 25 minutes. The student portal and the Class pages call `Relogio.init(25)`, which fills the "Tempo de Sessão" counter in the page header ("Tempo restante para a expiração da sessão.") with 25 minutes and counts it down to "Sessão Expirada".

This was read from SIGAA, not measured. A partial run of `mcp/recording/measure_session.py` only showed the session still alive after 5 idle minutes, and it was stopped there. consigaa does not depend on the exact value: it must detect an expired session anyway (a page that comes back as the sign-in form) and sign in again, because a session can also end for other reasons, such as the Student signing in from a browser. The 25 minutes only tell it when to sign in again without trying first.

Without a session, `GET portais/discente/discente.jsf` answers `302` to the sign-in form on `autenticacao.ufrn.br` (seen on 2026-12-03). consigaa takes landing on that host as "signed out". An expired session was not recorded; if SIGAA shows its own expired page on `sigaa.ufrn.br` instead, consigaa reports that the page changed rather than signing in again.

## Network

On the maintainer's network, `sigaa.ufrn.br` publishes an IPv6 address that does not answer, while IPv4 answers in about 0.1 s. `httpx` tries IPv6 first and only falls back to IPv4 after the connect timeout, so each new connection took about 1 extra minute. The extension's HTTP client should not wait that long on IPv6, for example by connecting over IPv4 or using a short connect timeout.

## Where the Teacher of a Class is

On the enrollment certificate. "Turmas do Semestre" on the student portal has no Teacher, but Ensino > Emitir Atestado de Matrícula (`enrollment/certificate.html`) lists every Class of the semester in one page: Course code and name, Teachers, class number, enrollment status, classroom and schedule. consigaa reads the Classes from there.

The certificate opens with a POST to `portais/discente/discente.jsf` carrying the portal menu form (`menu:form_menu_discente`, its `id` and `javax.faces.ViewState`) and `jscook_action` set to the menu item `#{ portalDiscente.atestadoMatricula }`.

Each Teacher is a `span.docente` inside the Course cell. The recording has 1 Teacher per Class; how SIGAA lists a Class with 2 Teachers is not recorded, so consigaa assumes one `span.docente` each.

A semester without Classes was not recorded, neither on the certificate nor in "Turmas do Semestre". consigaa does not guess how it looks: when it reads no Class on either page, it says it found none and that, if the Student has Classes, it needs an update. It never answers that the Student has no Classes.

## Where the Attendance of a Class is

On the Class's "Frequência" page (Alunos > Frequência, `attendance/table.html`). consigaa gets there in 3 steps: the student portal, the Class's link in "Turmas do Semestre" (a POST with its `frontEndIdTurma`), then the "Frequência" item of the Class menu (`formMenu`, posted to `ava/index.jsf`). It opens the portal again before each Class, so every form it posts comes from the page just read.

The page lists each class day as "Presente", "N Falta(s)" or "Não Registrada", and ends with the counts consigaa reads, in class periods of 50 minutes:

- "Número de Aulas definidas pela CH do Componente": the Workload (72 in the recording).
- "Número de Aulas com Registro de Frequência": periods the Teacher recorded (65).
- "Presenças Registradas": periods present (59). Absences are the recorded periods minus these (6, the same as the 3 days of "2 Falta(s)").

A Class with no Attendance recorded was not recorded. consigaa assumes its page shows 0 recorded periods and answers "not recorded yet" instead of 0 absences. If the line is missing, it reports that the page changed.

The page itself states the attendance rule of the Regulations: present in at least 75% of the Workload, or in 75% of the class periods given when the Teacher recorded 90% of the Attendance, counting periods of 50 minutes. consigaa gives the limit from the Workload: at most 25% of it in absences, rounded down.

## Which Classes get no absence limit

The Regulations' calculations cover in-person Courses only. consigaa tells them apart by the "Tipo" each Class has on the enrollment certificate (`span.tipoComponente`, "MÓDULO" for both Classes in the recording) and calculates only for "DISCIPLINA" and "MÓDULO". Any other type, such as "ATIVIDADE" (internships, final papers) or "BLOCO", gets its absences without a limit.

Not recorded, and assumed:

- **Other types**: the recording only has "MÓDULO". The other names are SIGAA's component types, not seen on a page.
- **EaD Classes**: no recorded page says whether a Class is distance learning. consigaa cannot tell them apart yet and calculates their limit like any in-person Class.

## Where the Announcements of a Class are

On the Class's "Notícias" page (Turma > Notícias, `announcements/list.html`), reached like the Attendance: the student portal, the Class's link, then the "Notícias" item of the Class menu. The list shows each Announcement's title and date (no time), newest first. Each row's link posts the list form with the Announcement's `id` to `ava/NoticiaTurma/listar.jsf`, which answers with "Visualização de Notícia" (`announcements/opened.html`): title, date with time and the text.

consigaa filters by the list's dates first and only opens the Announcements inside the period asked for, so "today" costs one request per Announcement of the day.

Not recorded, and assumed:

- **Who wrote it**: neither page names the author. consigaa gives the Teachers of the Class, from the enrollment certificate.
- **Opening several in a row**: consigaa posts the same list form (same `javax.faces.ViewState`) once per Announcement, without going back to the list in between. The recording opened only 1. If SIGAA refuses a reused view, the second Announcement comes back as some other page and consigaa reports that the page changed.
- **A Class with no Announcements**: taken to show the "Notícias" form without a table, which gives an empty list.

## Where the Assessments of a Class are

On the Class's "Avaliações" page (Atividades > Avaliações, `assessments/list.html`), reached like the Attendance: the portal, the Class's link, then the "Avaliações" item of the Class menu. Under "Datas de Avaliações", a `table.listing` has 1 row per Assessment: date (`23/09/2026`), time slot in the schedule code (`M34`) and description. consigaa reads every row and keeps those from today on, in Natal's time (UTC-3).

consigaa reads this page rather than "Minhas atividades" on the portal because it lists every Assessment with its time slot; the portal shows the Assessment of LFA without one.

No recorded page gives where an Assessment takes place: the table has no location column, and the "Visualizar" detail of an Assessment was not recorded. consigaa gives no location.

A Class with no Assessment dates was not recorded. consigaa assumes its page keeps the "Datas de Avaliações" box without the table and answers with no Assessments. If the box is missing, it reports that the page changed.
