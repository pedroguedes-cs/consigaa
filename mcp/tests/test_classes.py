import anyio
import pytest
from mcp import Client

from server import build_server
from fake_sigaa_site import FakeSigaa, page

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"
TRY_AGAIN_OR_UPDATE = "SIGAA may be having trouble, so try again in a few minutes; if it keeps happening, consigaa needs an update"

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
        ("login/sign-in-form.html", 'action="/sso-server/login', 'data-action="/sso-server/login', "the sign-in page"),
        ("portal/home.html", "portalDiscente.atestadoMatricula", "portalDiscente.outraCoisa", "the student portal"),
    ],
)
async def test_says_clearly_when_sigaa_changed_a_page(fixture, old, new, page_name):
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={fixture: page(fixture).replace(old, new)})
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        result = await client.call_tool("list_classes")

    assert result.is_error
    assert f"UFRN's SIGAA showed {page_name} in a way consigaa does not recognize" in result.content[0].text
    assert TRY_AGAIN_OR_UPDATE in result.content[0].text
