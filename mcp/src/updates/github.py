"""Asks GitHub which consigaa release is the latest. Sends nothing about the Student."""

import logging

import httpx

from product import GITHUB_REPO

LATEST_RELEASE_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

logger = logging.getLogger(__name__)


class LatestRelease:
    def __init__(self, transport: httpx.BaseTransport | None = None):
        self.http = httpx.Client(
            transport=transport,
            timeout=httpx.Timeout(10),
            headers={"Accept": "application/vnd.github+json", "User-Agent": "consigaa"},
        )

    def tag(self) -> str | None:
        """The latest release's tag, such as v0.9.0; None when GitHub cannot say."""
        try:
            tag = self.http.get(LATEST_RELEASE_URL).raise_for_status().json()["tag_name"]
        except Exception as error:
            # Any failure only means no warning this time: the Student's answer never depends on it.
            logger.info("Could not read the latest consigaa release: %r", error)
            return None
        return tag if isinstance(tag, str) else None
