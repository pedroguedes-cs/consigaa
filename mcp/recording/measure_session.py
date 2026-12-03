"""Measures how long an idle SIGAA session lasts, using your own login.

Run it only on your own computer, with the credentials in environment variables:
    SIGAA_USER=... SIGAA_PASSWORD=... uv run python recording/measure_session.py

It logs in, stays idle for growing intervals and checks whether the session is
still alive after each one. Each check counts as activity, so every interval is
a clean idle period. Once a session dies, it narrows the gap with new logins.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Protocol
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

DEFAULT_BASE_URL = "https://sigaa.ufrn.br"
DEFAULT_WAITS = [5, 10, 15, 20, 30, 45, 60, 90, 120, 180, 240]
LOGIN_PAGE = "/sigaa/verTelaLogin.do"
PORTAL = "/sigaa/portais/discente/discente.jsf"


class LoginFailed(Exception):
    pass


class Session(Protocol):
    def is_alive(self) -> bool: ...


@dataclass
class Result:
    alive_after: float
    dead_after: float | None

    def describe(self) -> str:
        if self.dead_after is None:
            return f"The session was still alive after {self.alive_after:g} idle minutes, the longest wait tried."
        return (
            f"The session survives {self.alive_after:g} idle minutes "
            f"and expires before {self.dead_after:g} idle minutes."
        )


class SigaaSession:
    """Logs in through UFRN's single sign-on (CAS), which hands the session back to SIGAA."""

    def __init__(self, user: str, password: str, base_url: str = DEFAULT_BASE_URL):
        self.client = httpx.Client(base_url=base_url, follow_redirects=True, timeout=60)
        login_page = self.client.get(LOGIN_PAGE)
        form = BeautifulSoup(login_page.text, "html.parser").find("form", id="login-form")
        if form is None:
            raise LoginFailed(f"No login form at {login_page.url}. The login flow may have changed.")
        data = {i["name"]: i.get("value", "") for i in form.find_all("input") if i.get("name")}
        data.update(username=user, password=password)
        response = self.client.post(urljoin(str(login_page.url), form["action"]), data=data)
        if is_login_page(response) or not self.is_alive():
            raise LoginFailed(f"Login did not reach the portal (ended at {response.url.host}{response.url.path}).")

    def is_alive(self) -> bool:
        response = self.client.get(PORTAL)
        return response.status_code == 200 and response.url.path == PORTAL and not is_login_page(response)


def is_login_page(response: httpx.Response) -> bool:
    return "sso-server" in response.url.path or 'id="login-form"' in response.text


def measure(
    start_session: Callable[[], Session],
    waits: list[float],
    *,
    resolution: float = 5,
    sleep: Callable[[float], None] = time.sleep,
    log: Callable[[str], None] = print,
) -> Result:
    session = start_session()
    alive_after, dead_after = 0.0, None
    for wait in waits:
        if idle(session, wait, sleep, log):
            alive_after = wait
        else:
            dead_after = wait
            break
    if dead_after is None:
        return Result(alive_after, None)

    session = start_session()
    while dead_after - alive_after > resolution:
        wait = (alive_after + dead_after) / 2
        if idle(session, wait, sleep, log):
            alive_after = wait
        else:
            dead_after = wait
            session = start_session()
    return Result(alive_after, dead_after)


def idle(session: Session, minutes: float, sleep: Callable[[float], None], log: Callable[[str], None]) -> bool:
    log(f"{datetime.now():%H:%M} idle for {minutes:g} min...")
    sleep(minutes * 60)
    alive = session.is_alive()
    log(f"{datetime.now():%H:%M} after {minutes:g} min: {'alive' if alive else 'expired'}")
    return alive


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--waits", type=float, nargs="+", default=DEFAULT_WAITS, help="idle minutes to try, in order")
    parser.add_argument("--resolution", type=float, default=5, help="stop narrowing when the gap is this small, in minutes")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    args = parser.parse_args(argv)

    if os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS"):
        print("This script uses a real SIGAA login and only runs on your own computer.", file=sys.stderr)
        return 2
    user, password = os.environ.get("SIGAA_USER"), os.environ.get("SIGAA_PASSWORD")
    if not user or not password:
        print("Set SIGAA_USER and SIGAA_PASSWORD in this terminal first.", file=sys.stderr)
        return 2

    try:
        result = measure(lambda: SigaaSession(user, password, args.base_url), sorted(args.waits), resolution=args.resolution)
    except LoginFailed as error:
        print(error, file=sys.stderr)
        return 1
    print(result.describe())
    return 0


if __name__ == "__main__":
    sys.exit(main())
