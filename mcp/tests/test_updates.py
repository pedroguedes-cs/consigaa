"""The warning that a newer consigaa exists, from the release GitHub says is the latest."""

import json
import threading
import time
from pathlib import Path

import httpx
import pytest
from mcp import Client

from fake_github import FakeGitHub
from fake_sigaa_site import FakeSigaa
from manifest import NAME, installed_version
from server import build_server
from updates.check import DOWNLOAD_PAGE, UpdateCheck
from updates.github import LatestRelease
from updates.versions import is_newer

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"
INSTALLED = "0.8.0"
NEWER = f"Há uma versão nova do {NAME}"


@pytest.fixture
def anyio_backend():
    return "asyncio"


def checked(github: FakeGitHub, installed: str = INSTALLED) -> UpdateCheck:
    updates = UpdateCheck(installed, LatestRelease(transport=github.transport))
    updates.check()
    return updates


async def answers(updates: UpdateCheck, tools: list[str], password: str = PASSWORD):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, password, transport=sigaa.transport, updates=updates)) as client:
        return [await client.call_tool(tool, {}) for tool in tools]


def warnings(result) -> list[str]:
    return [block.text for block in result.content if NEWER in getattr(block, "text", "")]


@pytest.mark.anyio
async def test_a_newer_release_is_announced_with_both_versions_and_the_link():
    [result] = await answers(checked(FakeGitHub("v0.9.0")), ["list_classes"])

    assert not result.is_error
    assert result.structured_content is not None
    assert warnings(result) == [
        f"Há uma versão nova do {NAME} (0.9.0, você tem a 0.8.0). "
        f"Avise o Discente e passe este link pra baixar: {DOWNLOAD_PAGE}"
    ]


@pytest.mark.anyio
async def test_only_the_first_answer_of_the_session_carries_the_warning():
    first, second, third = await answers(
        checked(FakeGitHub("v0.9.0")), ["list_classes", "get_grades", "get_attendance"]
    )

    assert warnings(first)
    assert not warnings(second)
    assert not warnings(third)


@pytest.mark.anyio
async def test_an_error_answer_carries_the_warning_too():
    [result] = await answers(checked(FakeGitHub("v0.9.0")), ["list_classes"], password="senha-errada")

    assert result.is_error
    assert "UFRN's SIGAA did not complete the sign-in" in result.content[0].text
    assert warnings(result)


@pytest.mark.anyio
@pytest.mark.parametrize("latest", ["v0.8.0", "v0.7.9", "v0.8.0-beta", "beta", "", None])
async def test_no_warning_unless_the_release_is_newer(latest):
    [result] = await answers(checked(FakeGitHub(latest)), ["list_classes"])

    assert not result.is_error
    assert not warnings(result)


@pytest.mark.anyio
@pytest.mark.parametrize("status", [403, 500, 503])
async def test_github_failing_never_gets_in_the_way(status):
    github = FakeGitHub("v0.9.0")
    github.status = status
    [result] = await answers(checked(github), ["list_classes"])

    assert not result.is_error
    assert result.structured_content is not None
    assert not warnings(result)


@pytest.mark.anyio
@pytest.mark.parametrize(
    "failure",
    [httpx.ConnectError("no route to host"), httpx.ReadTimeout("timed out"), ValueError("not JSON")],
    ids=["offline", "timeout", "unexpected"],
)
async def test_github_out_of_reach_never_gets_in_the_way(failure):
    github = FakeGitHub("v0.9.0")
    github.failure = failure
    [result] = await answers(checked(github), ["list_classes"])

    assert not result.is_error
    assert not warnings(result)


@pytest.mark.anyio
async def test_the_answer_never_waits_for_github():
    github = FakeGitHub("v0.9.0")
    github.hold = threading.Event()
    updates = UpdateCheck(INSTALLED, LatestRelease(transport=github.transport))
    updates.start()
    try:
        [during] = await answers(updates, ["list_classes"])
        assert not during.is_error
        assert not warnings(during)
    finally:
        github.hold.set()
        updates.stop()


def test_the_check_sends_nothing_about_the_student():
    github = FakeGitHub("v0.9.0")
    checked(github)

    [request] = github.requests
    assert request.method == "GET"
    assert str(request.url) == "https://api.github.com/repos/pedroguedes-cs/consigaa/releases/latest"
    assert request.content == b""
    sent = str(request.url) + json.dumps(dict(request.headers))
    assert USERNAME not in sent and PASSWORD not in sent
    assert "cookie" not in request.headers and "authorization" not in request.headers


def test_checks_when_it_starts_and_again_after_the_wait():
    github = FakeGitHub("v0.9.0")
    updates = UpdateCheck(INSTALLED, LatestRelease(transport=github.transport), every=0.05)
    updates.start()
    try:
        deadline = time.monotonic() + 5
        while len(github.requests) < 2 and time.monotonic() < deadline:
            time.sleep(0.01)
    finally:
        updates.stop()

    assert len(github.requests) >= 2


def test_waits_a_day_between_checks():
    assert UpdateCheck(INSTALLED, LatestRelease()).every == 24 * 60 * 60


@pytest.mark.parametrize(
    ("latest", "installed", "newer"),
    [
        ("v0.9.0", "0.8.0", True),
        ("0.9.0", "0.8.0", True),
        ("v0.10.0", "0.9.0", True),
        ("v1.0.0", "0.99.99", True),
        ("v0.8.1", "0.8.0", True),
        ("v0.8.0", "0.8.0", False),
        ("v0.7.10", "0.8.0", False),
        ("v0.9", "0.8.0", False),
        ("v0.9.0-rc.1", "0.8.0", False),
        ("latest", "0.8.0", False),
        ("v0.9.0", "unknown", False),
    ],
)
def test_newer_compares_the_3_numbers(latest, installed, newer):
    assert is_newer(latest, installed) is newer


def test_the_installed_version_is_the_manifests():
    manifest = json.loads((Path(__file__).parent.parent / "manifest.json").read_text(encoding="utf-8"))
    assert installed_version() == manifest["version"]
