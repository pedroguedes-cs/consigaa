"""A fake UFRN SIGAA that answers with the recorded fixtures.

It plays the sign-in on autenticacao.ufrn.br and the student portal on
sigaa.ufrn.br, so the extension can be exercised without the network.
"""

from pathlib import Path
from urllib.parse import parse_qs

import httpx

FIXTURES = Path(__file__).parent / "fixtures" / "sigaa"

SIGN_IN_URL = "https://autenticacao.ufrn.br/sso-server/login?service=https%3A%2F%2Fsigaa.ufrn.br%2Fsigaa%2Flogin%2Fcas"
PORTAL_URL = "https://sigaa.ufrn.br/sigaa/portais/discente/discente.jsf"


def page(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


class FakeSigaa:
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.sessions = 0
        self._session: str | None = None
        self.transport = httpx.MockTransport(self._handle)

    def expire_session(self) -> None:
        self._session = None

    def _handle(self, request: httpx.Request) -> httpx.Response:
        host, path = request.url.host, request.url.path
        if host == "autenticacao.ufrn.br" and path == "/sso-server/login":
            if request.method == "GET":
                return httpx.Response(200, html=page("login/sign-in-form.html"))
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            signed_in = (
                form.get("username") == self.username
                and form.get("password") == self.password
                and form.get("lt")
                and form.get("execution")
            )
            if not signed_in:
                return httpx.Response(200, html=page("login/sign-in-form.html"))
            return httpx.Response(302, headers={"Location": "https://sigaa.ufrn.br/sigaa/login/cas?ticket=ST-1"})
        if host == "sigaa.ufrn.br" and path == "/sigaa/login/cas":
            self.sessions += 1
            self._session = f"S{self.sessions}"
            return httpx.Response(
                302,
                headers={"Location": PORTAL_URL, "Set-Cookie": f"JSESSIONID={self._session}; Path=/sigaa"},
            )
        if host == "sigaa.ufrn.br" and path == "/sigaa/portais/discente/discente.jsf":
            if self._session is None or request.headers.get("Cookie") != f"JSESSIONID={self._session}":
                return httpx.Response(302, headers={"Location": SIGN_IN_URL})
            if request.method == "GET":
                return httpx.Response(200, html=page("portal/home.html"))
            form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
            if "portalDiscente.atestadoMatricula" in form.get("jscook_action", "") and form.get("javax.faces.ViewState"):
                return httpx.Response(200, html=page("enrollment/certificate.html"))
            return httpx.Response(500)
        return httpx.Response(404)
