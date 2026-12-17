"""What every tool says when reading SIGAA goes wrong, and how it gets past an expired session."""

import httpx
import pytest
from mcp import Client

from modules.classes.scraper import semester_classes
from server import build_server
from fake_sigaa_site import FakeSigaa, page
from manifest import NAME

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"
UNKNOWN = f"in a way {NAME} does not recognize"
NO_CLASSES = (
    f"{NAME} found no Classes of the Student this semester in UFRN's SIGAA; "
    f"if the Student has Classes, {NAME} needs an update to read them"
)
TRY_AGAIN_OR_UPDATE = f"SIGAA may be having trouble, so try again in a few minutes; if it keeps happening, {NAME} needs an update"
TOOLS = ["list_classes", "get_attendance", "get_announcements", "get_assessments", "get_grades"]
SETTINGS = f"in Claude Desktop, under Settings > Plugins > {NAME} > Settings"


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def ask(tool: str, transport: httpx.BaseTransport, password: str = PASSWORD):
    async with Client(build_server(USERNAME, password, transport=transport)) as client:
        return await client.call_tool(tool, {})


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_a_wrong_password_points_to_the_extension_settings(tool):
    result = await ask(tool, FakeSigaa(USERNAME, PASSWORD).transport, password="senha-errada")

    assert result.is_error
    message = result.content[0].text
    assert "UFRN's SIGAA did not complete the sign-in" in message
    assert f"check the SIGAA username and password {SETTINGS}" in message
    assert "senha-errada" not in message


@pytest.mark.anyio
@pytest.mark.parametrize("status", [401, 403])
async def test_a_wrong_password_refused_with_an_http_error_is_still_a_wrong_password(status):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.refused_sign_in_status = status
    result = await ask("list_classes", sigaa.transport, password="senha-errada")

    assert result.is_error
    assert f"check the SIGAA username and password {SETTINGS}" in result.content[0].text


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_a_missing_password_points_to_the_extension_settings(tool):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    result = await ask(tool, sigaa.transport, password="")

    assert result.is_error
    assert f"the SIGAA username and password are not set; fill them in {SETTINGS}" in result.content[0].text
    assert sigaa.sessions == 0


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("status", [500, 502, 503])
@pytest.mark.parametrize("host", ["sigaa.ufrn.br", "autenticacao.ufrn.br"])
async def test_sigaa_down_is_not_the_students_problem(tool, status, host):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.answer_with_error(host, status)
    result = await ask(tool, sigaa.transport)

    assert result.is_error
    message = result.content[0].text
    assert f"UFRN's SIGAA answered with error {status}" in message
    assert "SIGAA is down or overloaded, on UFRN's side: nothing the Student did or can fix" in message
    assert "try again later" in message


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_sigaa_too_slow_to_answer_is_not_the_students_problem(tool):
    def too_slow(request):
        raise httpx.ReadTimeout("timed out", request=request)

    result = await ask(tool, httpx.MockTransport(too_slow))

    assert result.is_error
    message = result.content[0].text
    assert "UFRN's SIGAA did not answer in time" in message
    assert "SIGAA is down or overloaded, on UFRN's side" in message


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_sigaa_out_of_reach_asks_to_check_the_internet_first(tool):
    def offline(request):
        raise httpx.ConnectError("no route to host", request=request)

    result = await ask(tool, httpx.MockTransport(offline))

    assert result.is_error
    message = result.content[0].text
    assert "could not reach UFRN's SIGAA; check the internet connection" in message
    assert "if it works, SIGAA is down or overloaded, on UFRN's side" in message


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_signs_in_again_without_a_word_when_the_session_expires(tool):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        first = await client.call_tool(tool, {})
        sigaa.expire_session()
        # Without the kept Classes, list_classes would not go back to SIGAA at all.
        semester_classes.cache_clear()
        second = await client.call_tool(tool, {})

    assert not second.is_error
    assert second.structured_content == first.structured_content
    assert sigaa.sessions == 2


# Made up, not recorded: any page with none of what consigaa reads, such as an error page.
UNEXPECTED = "<html><body><h2>Comportamento Inesperado!</h2><p>Tente novamente.</p></body></html>"


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
async def test_a_page_it_does_not_recognize_is_an_error_never_data(tool):
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"portal/home.html": UNEXPECTED})
    result = await ask(tool, sigaa.transport)

    assert result.is_error
    assert result.structured_content is None
    assert f"{NAME} needs an update" in result.content[0].text


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("old", "new"),
    [('class="codigo"', 'class="cod"'), ('id="matriculas"', 'id="turmas"')],
)
async def test_a_certificate_without_classes_it_can_read_does_not_claim_an_empty_semester(old, new):
    certificate = page("enrollment/certificate.html").replace(old, new)
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})
    result = await ask("list_classes", sigaa.transport)

    assert result.is_error
    assert NO_CLASSES in result.content[0].text


@pytest.mark.anyio
async def test_a_certificate_with_one_class_it_cannot_read_has_changed():
    certificate = page("enrollment/certificate.html").replace('class="codigo"', 'class="cod"', 1)
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})
    result = await ask("list_classes", sigaa.transport)

    assert result.is_error
    assert f"UFRN's SIGAA showed the enrollment certificate in a way {NAME} does not recognize" in result.content[0].text


@pytest.mark.anyio
@pytest.mark.parametrize("tool", ["get_attendance", "get_announcements", "get_assessments", "get_grades"])
@pytest.mark.parametrize(
    ("old", "new"),
    [("form_acessarTurmaVirtual", "form_turma"), ('id="turmas-portal"', 'id="turmas"')],
)
async def test_a_portal_without_classes_it_can_read_does_not_claim_an_empty_semester(tool, old, new):
    portal = page("portal/home.html").replace(old, new)
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"portal/home.html": portal})
    result = await ask(tool, sigaa.transport)

    assert result.is_error
    assert NO_CLASSES in result.content[0].text


@pytest.mark.anyio
@pytest.mark.parametrize("tool", TOOLS)
@pytest.mark.parametrize("status", [403, 404, 410])
async def test_a_page_sigaa_refuses_to_open_asks_for_an_update(tool, status):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.answer_with_error("sigaa.ufrn.br", status)
    result = await ask(tool, sigaa.transport)

    assert result.is_error
    message = result.content[0].text
    assert f"UFRN's SIGAA showed the page at /sigaa/portais/discente/discente.jsf {UNKNOWN} (error {status})" in message
    assert TRY_AGAIN_OR_UPDATE in message


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("tool", "name"),
    [(tool, "portal/home.html") for tool in TOOLS]
    + [(tool, "enrollment/certificate.html") for tool in TOOLS if tool != "get_assessments"]
    + [(tool, "class/home.html") for tool in TOOLS if tool != "list_classes"],
)
async def test_a_page_sigaa_shows_wrong_only_once_goes_unnoticed(tool, name):
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    expected = await ask(tool, sigaa.transport)
    sigaa.glitch(name, UNEXPECTED)
    result = await ask(tool, sigaa.transport)

    assert not result.is_error
    assert result.structured_content == expected.structured_content
