from datetime import date

import pytest
from mcp import Client

from server import build_server
from fake_sigaa_site import FakeSigaa, page
from manifest import NAME

USERNAME = "usuario.1"
PASSWORD = "senha-de-teste"

LFA = "LINGUAGENS FORMAIS E AUTÔMATOS"
LFA_ID = "0E540764D5318538264191D3F026E8365B60388F"
SECOND_ASSESSMENT = {"course": "GRAFOS", "date": "2026-11-04", "time_slot": "M34", "description": "Prova unidade 2"}


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def on(monkeypatch):
    def set_today(day: date):
        monkeypatch.setattr("sigaa.clock.today", lambda: day)

    return set_today


async def assessments(sigaa: FakeSigaa, **arguments):
    async with Client(build_server(USERNAME, PASSWORD, transport=sigaa.transport)) as client:
        return await client.call_tool("get_assessments", arguments)


@pytest.mark.anyio
async def test_gives_the_upcoming_assessments_of_the_class_asked_for(on):
    on(date(2026, 10, 1))
    result = await assessments(FakeSigaa(USERNAME, PASSWORD), class_name="grafos")

    assert not result.is_error, result.content
    assert result.structured_content == {"result": [SECOND_ASSESSMENT]}


def assessments_page(*rows: tuple[str, str, str]) -> str:
    """The "Avaliações" page of a Class whose Teacher scheduled `rows` of (date, time, description).

    With no rows, the page has no table, as assumed for a Class without Assessment dates.
    """
    original = page("assessments/list.html")
    start = original.index('<table class="listing">')
    end = original.index("</table>", start) + len("</table>")
    listed = "".join(f"<tr><td>{day}</td><td>{time}</td><td>{text}</td><td></td></tr>" for day, time, text in rows)
    table = f'<table class="listing"><tbody>{listed}</tbody></table>' if rows else ""
    return original[:start] + table + original[end:]


@pytest.mark.anyio
async def test_gives_every_class_of_the_semester_by_date_when_none_is_named(on):
    on(date(2026, 10, 1))
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.assessments[LFA_ID] = assessments_page(("16/12/2026", "", "3ª Avaliação"), ("01/10/2026", "T56", "2ª Avaliação"))

    result = await assessments(sigaa)

    assert result.structured_content == {
        "result": [
            {"course": LFA, "date": "2026-10-01", "time_slot": "T56", "description": "2ª Avaliação"},
            SECOND_ASSESSMENT,
            {"course": LFA, "date": "2026-12-16", "time_slot": None, "description": "3ª Avaliação"},
        ]
    }


@pytest.mark.anyio
async def test_no_upcoming_assessment_gives_an_empty_list(on):
    on(date(2026, 11, 5))
    result = await assessments(FakeSigaa(USERNAME, PASSWORD), class_name="grafos")

    assert not result.is_error, result.content
    assert result.structured_content == {"result": []}


@pytest.mark.anyio
async def test_a_class_without_assessment_dates_gives_none(on):
    on(date(2026, 10, 1))
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.assessments[LFA_ID] = assessments_page()

    result = await assessments(sigaa, class_name="LFA")

    assert not result.is_error, result.content
    assert result.structured_content == {"result": []}


@pytest.mark.anyio
async def test_says_clearly_when_sigaa_changed_the_assessments_page(on):
    on(date(2026, 10, 1))
    sigaa = FakeSigaa(USERNAME, PASSWORD)
    sigaa.assessments[LFA_ID] = page("assessments/list.html").replace("<td>Prova 1 grafos</td>", "").replace(
        "23/09/2026", "23 de setembro"
    )

    result = await assessments(sigaa, class_name="LFA")

    assert result.is_error
    assert f"UFRN's SIGAA showed the Assessments page in a way {NAME} does not recognize" in result.content[0].text
