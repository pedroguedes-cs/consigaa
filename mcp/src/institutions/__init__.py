"""What changes from one Institution's SIGAA to another's."""

from typing import Protocol

import httpx


class Institution(Protocol):
    name: str
    portal_url: str

    def sign_in(self, http: httpx.Client, username: str, password: str) -> httpx.Response:
        """Signs the Student in and returns the last page SIGAA answered with."""
        ...

    def is_sign_in_page(self, response: httpx.Response) -> bool:
        """Whether SIGAA answered with the sign-in page instead of what was asked."""
        ...
