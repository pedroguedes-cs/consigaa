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
GRAFOS_UNITS = [{"unit": 1, "grade": 1.2}, {"unit": 2, "grade": None}, {"unit": 3, "grade": None}]
# 1,2 in Unid. 1 is below 4,0: direct approval is out of reach, so no grade is needed in the Units left.
GRAFOS_OUTLOOK = {"outcome": "units_in_progress", "needed_in_remaining_units": None, "needed_in_make_up": None}
GRAFOS = {
    "course": "GRAFOS",
    "units": GRAFOS_UNITS,
    "make_up_grade": None,
    "partial_average": 1.2,
    "averaged_units": [1],
    "outlook": GRAFOS_OUTLOOK,
}


@pytest.fixture
def anyio_backend():
    return "asyncio"


async def grades(sigaa: FakeSigaa, **arguments):
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        return await client.call_tool("get_grades", arguments)


@pytest.mark.anyio
async def test_gives_the_unit_grades_of_the_class_asked_for():
    result = await grades(FakeSigaa(USERNAME, PASSWORD), class_name="grafos")

    assert not result.is_error, result.content
    assert result.structured_content == {"result": [GRAFOS]}


def with_unit_grades(first: str, *others: str) -> str:
    """The "Ver Notas" page with these grades in Unid. 1, then Unid. 2, Unid. 3 and Reposição; the rest stay blank."""
    table = page("grades/table.html").replace("1,2", first)
    blank = re.compile(r'(<td style="border-right: 1px solid #888; text-align: right">)\s*(</td>)')
    for grade in others:
        assert blank.search(table)
        table = blank.sub(lambda cell: cell.group(1) + grade + cell.group(2), table, count=1)
    return table


@pytest.mark.anyio
async def test_gives_every_class_of_the_semester_when_none_is_named():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("8,5", "6,0")

    result = await grades(sigaa)

    lfa = [{"unit": 1, "grade": 8.5}, {"unit": 2, "grade": 6.0}, {"unit": 3, "grade": None}]
    assert result.structured_content == {
        "result": [
            GRAFOS,
            {
                "course": LFA,
                "units": lfa,
                "make_up_grade": None,
                "partial_average": 7.25,
                "averaged_units": [1, 2],
                "outlook": {"outcome": "units_in_progress", "needed_in_remaining_units": 4.0, "needed_in_make_up": None},
            },
        ]
    }


@pytest.mark.anyio
async def test_a_zero_is_a_posted_grade_and_counts_in_the_partial_average():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("9,0", "0,0")

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert lfa["units"] == [{"unit": 1, "grade": 9.0}, {"unit": 2, "grade": 0.0}, {"unit": 3, "grade": None}]
    assert (lfa["partial_average"], lfa["averaged_units"]) == (4.5, [1, 2])


@pytest.mark.anyio
async def test_no_partial_average_before_any_grade_is_posted():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("", "")

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert [unit["grade"] for unit in lfa["units"]] == [None, None, None]
    assert (lfa["partial_average"], lfa["averaged_units"]) == (None, [])


@pytest.mark.anyio
async def test_says_clearly_when_sigaa_changed_the_grades_page():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = page("grades/table.html").replace("Unid. ", "U")

    result = await grades(sigaa, class_name="LFA")

    assert result.is_error
    assert f"UFRN's SIGAA showed the grades page in a way {NAME} does not recognize" in result.content[0].text


@pytest.mark.anyio
async def test_says_the_grade_needed_in_the_last_unit_for_direct_approval():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("7,0", "5,0")

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert lfa["outlook"] == {"outcome": "units_in_progress", "needed_in_remaining_units": 6.0, "needed_in_make_up": None}


@pytest.mark.anyio
async def test_says_the_grade_needed_in_the_make_up_exam():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("5,0", "5,0", "5,0")

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert lfa["outlook"] == {"outcome": "make_up_exam", "needed_in_remaining_units": None, "needed_in_make_up": 5.0}


@pytest.mark.anyio
async def test_reads_the_make_up_grade_once_posted():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("5,0", "5,0", "5,0", "6,5")

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert lfa["make_up_grade"] == 6.5
    assert lfa["outlook"]["outcome"] == "approved"


@pytest.mark.anyio
async def test_failing_by_absences_comes_before_the_grades():
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.grades[LFA_ID] = with_unit_grades("9,0", "9,0", "9,0")
    # 65 recorded periods and 46 presences: 19 absences, over the limit of 18.
    sigaa.attendance[LFA_ID] = page("attendance/table.html").replace(
        "Presenças Registradas:</b> 59", "Presenças Registradas:</b> 46"
    )

    result = await grades(sigaa, class_name="LFA")

    [lfa] = result.structured_content["result"]
    assert lfa["outlook"] == {"outcome": "failed_by_absences", "needed_in_remaining_units": None, "needed_in_make_up": None}


@pytest.mark.anyio
async def test_a_course_outside_the_regulations_gets_its_grades_without_a_calculation():
    certificate = page("enrollment/certificate.html").replace("MÓDULO", "ATIVIDADE", 1)
    sigaa = FakeSigaa(USERNAME, PASSWORD, changed={"enrollment/certificate.html": certificate})

    result = await grades(sigaa, class_name="grafos")

    assert result.structured_content == {"result": [{**GRAFOS, "outlook": None}]}
