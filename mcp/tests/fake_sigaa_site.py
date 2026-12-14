"""A fake UFRN SIGAA that answers with the recorded fixtures.

It plays the sign-in on autenticacao.ufrn.br and the student portal on
sigaa.ufrn.br, so the extension can be exercised without the network.
"""

import re
import threading
from pathlib import Path
from urllib.parse import parse_qs

import httpx

FIXTURES = Path(__file__).parent / "fixtures" / "sigaa"

SIGN_IN_URL = "https://autenticacao.ufrn.br/sso-server/login?service=https%3A%2F%2Fsigaa.ufrn.br%2Fsigaa%2Flogin%2Fcas"
PORTAL_URL = "https://sigaa.ufrn.br/sigaa/portais/discente/discente.jsf"


def page(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


class FakeSigaa:
    def __init__(self, username: str, password: str, changed: dict[str, str] | None = None):
        self.username = username
        self.password = password
        self.changed = changed or {}
        self._glitches: dict[str, str] = {}
        self.sessions = 0
        self._session: str | None = None
        self._sign_in_forms = 0
        self._execution: str | None = None
        self._lock = threading.Lock()
        self.sign_in_meeting: threading.Barrier | None = None
        self.expire_after_next_portal = False
        self._errors: dict[str, int] = {}
        # The status a refused sign-in comes back with: not recorded, and some CAS servers answer 401.
        self.refused_sign_in_status = 200
        self._view_states: set[str] = set()
        self._open_class: str | None = None
        # Each Class's "Frequência" page, by the frontEndIdTurma that opens it.
        self.attendance: dict[str, str] = {}
        # Each Class's "Notícias" list, by frontEndIdTurma, and each Announcement page, by its id.
        self.announcement_lists: dict[str, str] = {}
        self.announcements: dict[str, str] = {}
        self.opened_announcements: list[str] = []
        self.certificates_opened = 0
        # Each Class's "Avaliações" page, by the frontEndIdTurma that opens it.
        self.assessments: dict[str, str] = {}
        # Each Class's "Ver Notas" page, by the frontEndIdTurma that opens it.
        self.grades: dict[str, str] = {}
        self.transport = httpx.MockTransport(self._handle)

    def make_sign_ins_meet(self, parties: int) -> None:
        """Holds each sign-in form until `parties` requests ask for one, or 1 second passes."""
        self.sign_in_meeting = threading.Barrier(parties, timeout=1)

    def glitch(self, name: str, html: str) -> None:
        """Shows `html` in place of the page `name` the next time it is opened, and only then."""
        self._glitches[name] = html

    def answer_with_error(self, host: str, status: int) -> None:
        """Makes `host` answer every request with the HTTP error `status`."""
        self._errors[host] = status

    def expire_session(self) -> None:
        self._session = None

    def _handle(self, request: httpx.Request) -> httpx.Response:
        host, path = request.url.host, request.url.path
        if host in self._errors:
            return httpx.Response(self._errors[host])
        if host == "autenticacao.ufrn.br" and path == "/sso-server/login":
            if request.method == "GET":
                return httpx.Response(200, html=self._sign_in_form())
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            with self._lock:
                # Like UFRN's SSO, only the most recent sign-in form is accepted.
                signed_in = (
                    form.get("username") == self.username
                    and form.get("password") == self.password
                    and form.get("lt")
                    and form.get("execution") == self._execution
                )
            if not signed_in:
                return httpx.Response(self.refused_sign_in_status, html=self._page("login/sign-in-form.html"))
            return httpx.Response(302, headers={"Location": "https://sigaa.ufrn.br/sigaa/login/cas?ticket=ST-1"})
        if host == "sigaa.ufrn.br" and path == "/sigaa/login/cas":
            self.sessions += 1
            self._session = f"S{self.sessions}"
            self._view_states = set()
            return httpx.Response(
                302,
                headers={"Location": PORTAL_URL, "Set-Cookie": f"JSESSIONID={self._session}; Path=/sigaa"},
            )
        if host == "sigaa.ufrn.br" and path == "/sigaa/portais/discente/discente.jsf":
            if self._session is None or request.headers.get("Cookie") != f"JSESSIONID={self._session}":
                return httpx.Response(302, headers={"Location": SIGN_IN_URL})
            if request.method == "GET":
                portal = self._portal()
                if self.expire_after_next_portal:
                    self.expire_after_next_portal = False
                    self._session = None
                return httpx.Response(200, html=portal)
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            if form.get("javax.faces.ViewState") not in self._view_states:
                # Like JSF, a form from another session is not run: the portal comes back.
                return httpx.Response(200, html=self._portal())
            if "portalDiscente.atestadoMatricula" in form.get("jscook_action", ""):
                self.certificates_opened += 1
                return httpx.Response(200, html=self._page("enrollment/certificate.html"))
            if "frontEndIdTurma" in form:
                self._open_class = form["frontEndIdTurma"]
                return httpx.Response(200, html=self._page("class/home.html"))
            return httpx.Response(500)
        if host == "sigaa.ufrn.br" and path == "/sigaa/ava/index.jsf" and request.method == "POST":
            if self._session is None or request.headers.get("Cookie") != f"JSESSIONID={self._session}":
                return httpx.Response(302, headers={"Location": SIGN_IN_URL})
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            if self._open_class and "formMenu:j_id_jsp_1879301362_97" in form:
                page_ = self.attendance.get(self._open_class) or self._page("attendance/table.html")
                return httpx.Response(200, html=page_)
            if self._open_class and "formMenu:j_id_jsp_1879301362_88" in form:
                return httpx.Response(200, html=self._announcement_list())
            if self._open_class and "formMenu:j_id_jsp_1879301362_126" in form:
                page_ = self.assessments.get(self._open_class) or self._page("assessments/list.html")
                return httpx.Response(200, html=page_)
            if self._open_class and "formMenu:j_id_jsp_1879301362_99" in form:
                page_ = self.grades.get(self._open_class) or self._page("grades/table.html")
                return httpx.Response(200, html=page_)
            return httpx.Response(500)
        if host == "sigaa.ufrn.br" and path == "/sigaa/ava/NoticiaTurma/listar.jsf" and request.method == "POST":
            if self._session is None or request.headers.get("Cookie") != f"JSESSIONID={self._session}":
                return httpx.Response(302, headers={"Location": SIGN_IN_URL})
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            if "id" not in form:
                return httpx.Response(500)
            self.opened_announcements.append(form["id"])
            return httpx.Response(200, html=self._announcement(form["id"]))
        return httpx.Response(404)

    def _page(self, name: str) -> str:
        """The recorded page, or the version a test changed."""
        if name in self._glitches:
            return self._glitches.pop(name)
        return self.changed.get(name) or page(name)

    def _announcement_list(self) -> str:
        return self.announcement_lists.get(self._open_class or "") or self._page("announcements/list.html")

    def _announcement(self, id_: str) -> str:
        """The recorded Announcement, or the same page with the title and date the list shows for `id_`."""
        if id_ in self.announcements:
            return self.announcements[id_]
        opened = self._page("announcements/opened.html")
        row = re.search(
            r'class="first">([^<]*)</td>\s*<td class="width75">([^<]*)</td>(?:(?!</tr>).)*' + rf"'id':'{id_}'",
            self._announcement_list(),
            re.S,
        )
        if row is None:
            return opened
        title, day = row.group(1).strip(), row.group(2).strip()
        opened = opened.replace("\t\t\tRetorno de aula em 30/11\n", f"\t\t\t{title}\n", 1)
        return opened.replace("\t\t\t24/11/2026 11:41 ", f"\t\t\t{day} 11:41 ", 1)

    def _portal(self) -> str:
        view_state = f"{self._session}-{len(self._view_states) + 1}"
        self._view_states.add(view_state)
        return self._page("portal/home.html").replace('value="j_id10"', f'value="{view_state}"')

    def _sign_in_form(self) -> str:
        if self.sign_in_meeting is not None:
            try:
                self.sign_in_meeting.wait()
            except threading.BrokenBarrierError:
                pass
        with self._lock:
            self._sign_in_forms += 1
            self._execution = f"e{self._sign_in_forms}s1"
            return self._page("login/sign-in-form.html").replace('value="e5s1"', f'value="{self._execution}"')
