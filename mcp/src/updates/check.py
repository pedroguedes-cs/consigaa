"""Checks for a newer consigaa in the background and warns in the next tool answer."""

import threading
from typing import Any

from mcp.server.context import CallNext, HandlerResult, ServerRequestContext

from manifest import NAME
from updates.github import LatestRelease
from updates.versions import is_newer

# The landing page, not the release page: its button and install steps are made for the Student.
DOWNLOAD_PAGE = "https://consigaa.pages.dev"
DAY = 24 * 60 * 60


class UpdateCheck:
    def __init__(self, installed: str, github: LatestRelease, every: float = DAY):
        self.installed = installed
        self.github = github
        self.every = every
        self._newer: str | None = None
        self._warned = False
        self._lock = threading.Lock()
        self._stopped = threading.Event()

    def check(self) -> None:
        """Asks GitHub once and keeps the answer for the next tool answer."""
        tag = self.github.tag()
        if tag is not None and is_newer(tag, self.installed):
            with self._lock:
                self._newer = tag.removeprefix("v")

    def start(self) -> None:
        """Checks now and every `every` seconds after, without holding up anything else."""

        def loop() -> None:
            while True:
                self.check()
                if self._stopped.wait(self.every):
                    return

        threading.Thread(target=loop, name="consigaa-update-check", daemon=True).start()

    def stop(self) -> None:
        self._stopped.set()

    def warning(self) -> str | None:
        """The warning, the first time it is asked for after a newer release is known; then None."""
        with self._lock:
            if self._newer is None or self._warned:
                return None
            self._warned = True
            return (
                f"Há uma versão nova do {NAME} ({self._newer}, você tem a {self.installed}). "
                f"Avise o Discente e passe este link pra baixar: {DOWNLOAD_PAGE}"
            )

    async def __call__(self, ctx: ServerRequestContext[Any, Any], call_next: CallNext) -> HandlerResult:
        """Server middleware: adds the warning after the content of a tool answer, an error one too."""
        result = await call_next(ctx)
        if ctx.method != "tools/call" or not isinstance(result, dict):
            return result
        warning = self.warning()
        if warning is None:
            return result
        return {**result, "content": [*result.get("content", []), {"type": "text", "text": warning}]}
