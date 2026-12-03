import anyio
import httpx
import pytest
from mcp import Client

from server import build_server
from fake_sigaa_site import FakeSigaa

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
async def test_a_wrong_password_is_reported_without_the_password():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, "senha-errada", transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert result.is_error
    message = result.content[0].text
    assert "did not accept the username and password" in message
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
