import anyio
import httpx
import pytest
from mcp import Client

from server import build_server
from fake_sigaa_site import FakeSigaa, page

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"

GRAFOS = {
    "course_code": "DIM0549",
    "course": "GRAFOS",
    "teachers": ["FERRAZ FARIAS MOURA"],
    "semester": "2026.2",
    "classroom": "Setor 3 - 3H4",
    "schedule": "24M34 (10/08/2026 - 11/12/2026), 247M34 (12/12/2026 - 19/12/2026)",
}
LFA = {
    "course_code": "DIM0606",
    "course": "LINGUAGENS FORMAIS E AUTÔMATOS",
    "teachers": ["CAMILA DA VASCONCELOS FABIO"],
    "semester": "2026.2",
    "classroom": "Setor 3 - 3E3",
    "schedule": "24M56 (10/08/2026 - 05/12/2026), 247M56 (06/12/2026 - 19/12/2026)",
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_lists_the_classes_of_the_semester():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert not result.is_error
    assert result.structured_content == {"result": [GRAFOS, LFA]}


@pytest.mark.anyio
async def test_a_refused_sign_in_is_reported_without_the_password():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, "senha-errada", transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert result.is_error
    message = result.content[0].text
    # A wrong password, a locked account and a captcha all land back on the sign-in page.
    assert "UFRN's SIGAA did not complete the sign-in" in message
    assert "check the username and password" in message
    assert "sign in at sigaa.ufrn.br in the browser" in message
    assert "senha-errada" not in message


@pytest.mark.anyio
async def test_signs_in_again_when_the_session_expires():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        await client.call_tool("list_classes")
        sigaa.expire_session()
        result = await client.call_tool("list_classes")

    assert result.structured_content == {"result": [GRAFOS, LFA]}
    assert sigaa.sessions == 2


@pytest.mark.anyio
async def test_says_when_sigaa_cannot_be_reached():
    def offline(request):
        raise httpx.ConnectError("no route to host", request=request)

    async with Client(build_server(USERNAME, PASSWORD, transport=httpx.MockTransport(offline))) as client:
        result = await client.call_tool("list_classes")

    assert result.is_error
    assert "could not reach UFRN's SIGAA" in result.content[0].text


@pytest.mark.anyio
async def test_two_questions_at_once_sign_in_only_once():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.make_sign_ins_meet(2)
    results = []
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:

        async def ask():
            results.append(await client.call_tool("list_classes"))

        async with anyio.create_task_group() as group:
            group.start_soon(ask)
            group.start_soon(ask)

    assert [r.structured_content for r in results] == [{"result": [GRAFOS, LFA]}] * 2
    assert sigaa.sessions == 1


@pytest.mark.anyio
async def test_starts_over_when_the_session_ends_between_the_portal_and_the_menu():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        await client.call_tool("list_classes")
        sigaa.expire_after_next_portal = True
        result = await client.call_tool("list_classes")

    assert result.structured_content == {"result": [GRAFOS, LFA]}


@pytest.mark.anyio
async def test_reads_a_certificate_without_tbody_tags():
    certificate = page("enrollment/certificate.html").replace("<tbody>", "").replace("</tbody>", "")
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert result.structured_content == {"result": [GRAFOS, LFA]}


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("fixture", "old", "new", "page_name"),
    [
        ("enrollment/certificate.html", "Letivo:", "Ano:", "the enrollment certificate"),
        ("enrollment/certificate.html", 'id="matriculas"', 'id="turmas"', "the enrollment certificate"),
        ("login/sign-in-form.html", 'action="/sso-server/login', 'data-action="/sso-server/login', "the sign-in page"),
        ("portal/home.html", "portalDiscente.atestadoMatricula", "portalDiscente.outraCoisa", "the student portal"),
    ],
)
async def test_says_clearly_when_sigaa_changed_a_page(fixture, old, new, page_name):
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={fixture: page(fixture).replace(old, new)})
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert result.is_error
    assert f"UFRN's SIGAA changed {page_name}" in result.content[0].text
    assert "consigaa needs an update" in result.content[0].text
