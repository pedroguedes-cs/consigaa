import re


import pytest
from mcp import Client

from server import build_server
from fake_sigaa_site import FakeSigaa, page
from manifest import NAME

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"

LFA = "LINGUAGENS FORMAIS E AUTÔMATOS"
LFA_ID = "0E540764D5318538264191D3F026E8365B60388F"
GRAFOS = {
    "course": "GRAFOS",
    "workload": 72,
    "recorded_periods": 65,
    "absences": 6,
    "absence_limit": {"limit": 18, "rounded_down": False, "absences_left": 12, "near_limit": False, "over_limit": False},
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def attendance(sigaa: FakeSigaa, **arguments):
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        return await client.call_tool("get_attendance", arguments)


@pytest.mark.anyio
async def test_gives_the_absences_and_workload_of_the_class_asked_for():
    result = await attendance(FakeSigaa(USERNAME, PASSWORD), class_name="GRAFOS")

    assert not result.is_error, result.content
    assert result.structured_content == {"result": [GRAFOS]}


@pytest.mark.anyio
async def test_gives_every_class_of_the_semester_when_none_is_named():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.attendance[LFA_ID] = page("attendance/table.html").replace(
        "Presenças Registradas:</b> 59", "Presenças Registradas:</b> 65"
    )

    result = await attendance(sigaa)

    lfa = {**GRAFOS, "course": LFA, "absences": 0, "absence_limit": {**GRAFOS["absence_limit"], "absences_left": 18}}
    assert result.structured_content == {"result": [GRAFOS, lfa]}


@pytest.mark.anyio
async def test_warns_when_the_student_is_near_the_absence_limit():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.attendance[LFA_ID] = page("attendance/table.html").replace(
        "Presenças Registradas:</b> 59", "Presenças Registradas:</b> 51"
    )

    result = await attendance(sigaa, class_name="LFA")

    assert result.structured_content["result"][0]["absence_limit"] == {
        "limit": 18,
        "rounded_down": False,
        "absences_left": 4,
        "near_limit": True,
        "over_limit": False,
    }


@pytest.mark.anyio
async def test_a_course_outside_the_regulations_gets_its_absences_without_a_limit():
    certificate = page("enrollment/certificate.html").replace("MÓDULO", "ATIVIDADE", 1)
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})

    result = await attendance(sigaa, class_name="GRAFOS")

    assert result.structured_content == {"result": [{**GRAFOS, "absence_limit": None}]}


def not_recorded() -> str:
    """The Frequência page of a Class whose Teacher has not recorded any Attendance yet."""
    table = page("attendance/table.html")
    table = re.sub(r"\d+ Falta\(s\)|Presente", '<span style="color: red;">Não Registrada</span>', table)
    table = table.replace("Presenças Registradas:</b> 59", "Presenças Registradas:</b> 0")
    return table.replace("Registro de Frequência:</b> 65", "Registro de Frequência:</b> 0")


@pytest.mark.anyio
async def test_attendance_not_recorded_yet_is_not_zero_absences():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.attendance[LFA_ID] = not_recorded()

    result = await attendance(sigaa, class_name="LFA")

    assert result.structured_content == {
        "result": [
            {
                "course": LFA,
                "workload": 72,
                "recorded_periods": 0,
                "absences": None,
                "absence_limit": {
                    "limit": 18,
                    "rounded_down": False,
                    "absences_left": None,
                    "near_limit": False,
                    "over_limit": False,
                },
            }
        ]
    }


def with_calculus() -> FakeSigaa:
    """A semester with CÁLCULO II (in place of GRAFOS) and CÁLCULO I (in place of LFA)."""
    portal = page("portal/home.html").replace(">GRAFOS</a>", ">CÁLCULO II</a>").replace(f">{LFA}</a>", ">CÁLCULO I</a>")
    certificate = (
        page("enrollment/certificate.html")
        .replace(" GRAFOS </span>", " CÁLCULO II </span>")
        .replace(f" {LFA} </span>", " CÁLCULO I </span>")
    )
    return FakeSigaa(USERNAME, PASSWORD, changed={"portal/home.html": portal, "enrollment/certificate.html": certificate})


@pytest.mark.anyio
@pytest.mark.parametrize("asked", ["cálculo 2", "Calculo II", "calc 2", "CÁLCULO II"])
async def test_recognizes_the_name_the_student_uses_for_a_class(asked):
    result = await attendance(with_calculus(), class_name=asked)

    assert not result.is_error, result.content
    assert result.structured_content == {"result": [{**GRAFOS, "course": "CÁLCULO II"}]}


@pytest.mark.anyio
async def test_an_ambiguous_name_gives_the_options():
    result = await attendance(with_calculus(), class_name="cálculo")

    assert result.is_error
    message = result.content[0].text
    assert "matches more than one Class: CÁLCULO II; CÁLCULO I" in message
    assert "Ask the Student which one" in message


@pytest.mark.anyio
async def test_an_unknown_name_gives_the_classes_of_the_semester():
    result = await attendance(FakeSigaa(USERNAME, PASSWORD), class_name="cálculo 2")

    assert result.is_error
    assert f'no Class of the semester matches "cálculo 2". The Classes are: GRAFOS; {LFA}' in result.content[0].text



@pytest.mark.anyio
async def test_starts_over_when_the_session_ends_on_the_way_to_a_class():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        await client.call_tool("list_classes")
        sigaa.expire_after_next_portal = True
        result = await client.call_tool("get_attendance", {"class_name": "grafos"})

    assert result.structured_content == {"result": [GRAFOS]}
    assert sigaa.sessions == 2


@pytest.mark.anyio
async def test_a_blank_class_name_gives_every_class():
    result = await attendance(FakeSigaa(USERNAME, PASSWORD), class_name="  ")

    assert [row["course"] for row in result.structured_content["result"]] == ["GRAFOS", LFA]


@pytest.mark.anyio
async def test_says_clearly_when_sigaa_changed_the_attendance_page():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.attendance[LFA_ID] = page("attendance/table.html").replace("Registro de Frequência:", "Registro:")

    result = await attendance(sigaa, class_name="LFA")

    assert result.is_error
    assert f"UFRN's SIGAA showed the Attendance page in a way {NAME} does not recognize" in result.content[0].text


@pytest.mark.anyio
async def test_says_clearly_when_a_class_is_missing_from_the_enrollment_certificate():
    certificate = page("enrollment/certificate.html").replace(" GRAFOS </span>", " GRAFOS II </span>")
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})

    result = await attendance(sigaa, class_name="GRAFOS")

    assert result.is_error
    assert f"UFRN's SIGAA showed the enrollment certificate in a way {NAME} does not recognize" in result.content[0].text
