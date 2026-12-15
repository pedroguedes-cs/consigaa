"""A fake GitHub API that answers which consigaa release is the latest."""

import threading

import httpx

LATEST_RELEASE_URL = "https://api.github.com/repos/pedroguedes-cs/consigaa/releases/latest"


class FakeGitHub:
    def __init__(self, latest_tag: str | None = None):
        # None: the repository has no release yet, and GitHub answers 404.
        self.latest_tag = latest_tag
        self.status: int | None = None
        self.failure: Exception | None = None
        self.requests: list[httpx.Request] = []
        # When set, each answer waits until the test lets it through.
        self.hold: threading.Event | None = None
        self.transport = httpx.MockTransport(self._handle)

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if self.hold is not None:
            self.hold.wait(timeout=5)
        if self.failure is not None:
            raise self.failure
        if str(request.url) != LATEST_RELEASE_URL:
            return httpx.Response(404, json={"message": "Not Found"})
        if self.status is not None:
            return httpx.Response(self.status, json={"message": "error"})
        if self.latest_tag is None:
            return httpx.Response(404, json={"message": "Not Found"})
        return httpx.Response(200, json={"tag_name": self.latest_tag, "draft": False, "prerelease": False})
