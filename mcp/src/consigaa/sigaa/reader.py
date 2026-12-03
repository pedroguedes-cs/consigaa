"""Reads the Student's data from SIGAA, signing in when needed."""

import httpx

from consigaa.academic import Class
from consigaa.institutions import Institution
from consigaa.sigaa import certificate, portal
from consigaa.sigaa.errors import SigaaError, SignInError


class SigaaReader:
    def __init__(
        self,
        institution: Institution,
        username: str,
        password: str,
        transport: httpx.BaseTransport | None = None,
    ):
        self.institution = institution
        self.username = username
        self.password = password
        self.http = httpx.Client(
            # IPv4 for every Institution: UFRN's IPv6 address may not answer, and falling back takes a minute.
            transport=transport or httpx.HTTPTransport(local_address="0.0.0.0", retries=1),
            follow_redirects=True,
            timeout=httpx.Timeout(30, connect=10),
        )

    def semester_classes(self) -> list[Class]:
        url = self.institution.portal_url
        fields = portal.menu_form(self._request("GET", url).text, "portalDiscente.atestadoMatricula")
        return certificate.enrolled_classes(self._request("POST", url, data=fields).text)

    def _request(self, method: str, url: str, data: dict[str, str] | None = None) -> httpx.Response:
        try:
            response = self.http.request(method, url, data=data)
            if self.institution.is_sign_in_page(response):
                self._sign_in()
                response = self.http.request(method, url, data=data)
            response.raise_for_status()
        except httpx.HTTPStatusError as error:
            raise SigaaError(
                f"{self.institution.name}'s SIGAA answered with error {error.response.status_code}; it may be down"
            ) from error
        except httpx.TransportError as error:
            raise SigaaError(
                f"could not reach {self.institution.name}'s SIGAA; check the internet connection"
            ) from error
        return response

    def _sign_in(self) -> None:
        if not self.username or not self.password:
            raise SignInError("the SIGAA username and password are not set in the extension's settings")
        response = self.institution.sign_in(self.http, self.username, self.password)
        if self.institution.is_sign_in_page(response):
            raise SignInError(f"{self.institution.name}'s SIGAA did not accept the username and password")
