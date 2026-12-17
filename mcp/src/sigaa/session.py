"""The connection to UFRN's SIGAA: keeps the session, signs in again when it expires."""

import re
import threading
from collections.abc import Callable
from typing import TypeVar

import httpx
from bs4 import BeautifulSoup

from manifest import NAME
from sigaa.errors import NoClassesFoundError, PageChangedError, SigaaError, SignInError
from sigaa.forms import input_values

PORTAL_URL = "https://sigaa.ufrn.br/sigaa/portais/discente/discente.jsf"
SIGN_IN_HOST = "autenticacao.ufrn.br"
SIGN_IN_URL = f"https://{SIGN_IN_HOST}/sso-server/login?service=https%3A%2F%2Fsigaa.ufrn.br%2Fsigaa%2Flogin%2Fcas"
PORTAL_MENU_FORM = "menu:form_menu_discente"
SETTINGS = f"in Claude Desktop, under Settings > Plugins > {NAME} > Settings"
DOWN = "SIGAA is down or overloaded, on UFRN's side: nothing the Student did or can fix; try again later"

T = TypeVar("T")


class Browser:
    """Opens SIGAA pages one after another, inside one visit."""

    def __init__(self, session: "SigaaSession"):
        self._session = session

    def get(self, url: str) -> str:
        return self._session._request("GET", url).text

    def submit(self, url: str, fields: dict[str, str]) -> str:
        return self._session._request("POST", url, data=fields).text


class SigaaSession:
    def __init__(self, username: str, password: str, transport: httpx.BaseTransport | None = None):
        self.username = username
        self.password = password
        self.http = httpx.Client(
            # SIGAA's IPv6 address may not answer, and falling back to IPv4 takes a minute.
            transport=transport or httpx.HTTPTransport(local_address="0.0.0.0", retries=1),
            follow_redirects=True,
            timeout=httpx.Timeout(30, connect=10),
        )
        # Claude may call tools in parallel; one sign-in at a time, or SIGAA refuses the second.
        self._lock = threading.Lock()

    def visit(self, path: Callable[[Browser], T]) -> T:
        """Runs `path`, which opens pages in order, as one visit to SIGAA."""
        with self._lock:
            browser = Browser(self)
            try:
                return path(browser)
            except _SessionRenewed:
                # The forms on the path belonged to the session that just ended, so start over in the new one.
                return path(browser)
            except (PageChangedError, NoClassesFoundError):
                # A page SIGAA shows wrong while in trouble comes back right the second time; a changed one does not.
                return path(browser)

    def open_portal_menu(self, action: str, read: Callable[[str], T]) -> T:
        """What `read` finds on the page the portal menu opens for `action`.

        An `action` is the menu item's JSF action, such as `portalDiscente.atestadoMatricula`.
        """
        return self.visit(lambda browser: read(browser.submit(PORTAL_URL, _menu_form(browser.get(PORTAL_URL), action))))

    def _request(self, method: str, url: str, data: dict[str, str] | None = None) -> httpx.Response:
        try:
            response = self.http.request(method, url, data=data)
            if _is_sign_in_page(response):
                self._sign_in()
                if method != "GET":
                    raise _SessionRenewed()
                response = self.http.request(method, url, data=data)
            response.raise_for_status()
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            if status >= 500:
                raise SigaaError(f"UFRN's SIGAA answered with error {status}; {DOWN}") from error
            # SIGAA refused what consigaa asked for, so the address or the form it posts no longer exists.
            raise PageChangedError(f"the page at {error.request.url.path}", f"error {status}") from error
        except httpx.TimeoutException as error:
            raise SigaaError(f"UFRN's SIGAA did not answer in time; {DOWN}") from error
        except httpx.TransportError as error:
            raise SigaaError(
                f"could not reach UFRN's SIGAA; check the internet connection, and if it works, {DOWN}"
            ) from error
        return response

    def _sign_in(self) -> None:
        """Signs in through UFRN's single sign-on (CAS) at autenticacao.ufrn.br."""
        if not self.username or not self.password:
            raise SignInError(f"the SIGAA username and password are not set; fill them in {SETTINGS}")
        form_page = self.http.get(SIGN_IN_URL).raise_for_status()
        if not _is_sign_in_page(form_page):
            # The single sign-on session is still open, so CAS went straight back to SIGAA.
            return
        form = BeautifulSoup(form_page.text, "html.parser").find("form", id="login-form")
        if form is None or not form.get("action"):
            raise PageChangedError("the sign-in page", "no sign-in form")
        fields = input_values(form)
        fields.update(username=self.username, password=self.password, submit="Entrar")
        answer = self.http.post(form_page.url.join(form["action"]), data=fields)
        if answer.is_server_error:
            answer.raise_for_status()
        # A refused sign-in was not recorded: CAS may answer it with the form and a 401 or 403.
        if _is_sign_in_page(answer):
            raise SignInError(
                f"UFRN's SIGAA did not complete the sign-in; check the SIGAA username and password {SETTINGS}, "
                "or sign in at sigaa.ufrn.br in the browser to see why"
            )


class _SessionRenewed(SigaaError):
    def __init__(self):
        super().__init__("UFRN's SIGAA ended the session twice in a row; try again")


def _is_sign_in_page(response: httpx.Response) -> bool:
    return response.url.host == SIGN_IN_HOST


def _menu_form(html: str, action: str) -> dict[str, str]:
    """The fields the portal menu posts to open the item that runs `action`."""
    form = BeautifulSoup(html, "html.parser").find("form", id=PORTAL_MENU_FORM)
    if form is None:
        raise PageChangedError("the student portal", "no menu")
    item = re.search(r"'([^']*#\{\s*" + re.escape(action) + r"\s*\}[^']*)'", html)
    if item is None:
        raise PageChangedError("the student portal", f"the menu has no {action}")
    fields = input_values(form)
    fields["jscook_action"] = item.group(1)
    return fields
