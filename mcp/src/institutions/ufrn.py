"""UFRN's SIGAA, signed in through UFRN's single sign-on (CAS)."""

import httpx
from bs4 import BeautifulSoup

SIGN_IN_HOST = "autenticacao.ufrn.br"
SIGN_IN_URL = f"https://{SIGN_IN_HOST}/sso-server/login?service=https%3A%2F%2Fsigaa.ufrn.br%2Fsigaa%2Flogin%2Fcas"


class Ufrn:
    name = "UFRN"
    portal_url = "https://sigaa.ufrn.br/sigaa/portais/discente/discente.jsf"

    def sign_in(self, http: httpx.Client, username: str, password: str) -> httpx.Response:
        form_page = http.get(SIGN_IN_URL)
        if not self.is_sign_in_page(form_page):
            # The single sign-on session is still open, so CAS went straight back to SIGAA.
            return form_page
        form = BeautifulSoup(form_page.text, "html.parser").find("form", id="login-form")
        fields = {
            field["name"]: field.get("value", "")
            for field in form.find_all("input")
            if field.get("name")
        }
        fields.update(username=username, password=password, submit="Entrar")
        return http.post(form_page.url.join(form["action"]), data=fields)

    def is_sign_in_page(self, response: httpx.Response) -> bool:
        return response.url.host == SIGN_IN_HOST


UFRN = Ufrn()
