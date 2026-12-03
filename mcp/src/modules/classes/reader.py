"""Reads the Classes from the enrollment certificate ("Atestado de Matrícula")."""

from bs4 import BeautifulSoup, Tag

from modules.classes.model import Class
from sigaa.errors import PageChangedError
from sigaa.session import SigaaSession

PAGE = "the enrollment certificate"


def semester_classes(sigaa: SigaaSession) -> list[Class]:
    """The Classes of the semester, opening the certificate from the portal menu."""
    return enrolled_classes(sigaa.open_portal_menu("portalDiscente.atestadoMatricula"))


def enrolled_classes(html: str) -> list[Class]:
    """The Classes the Student is enrolled in, as the certificate lists them."""
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", id="matriculas")
    if table is None:
        raise PageChangedError(PAGE, "no Classes table")
    semester = _semester(soup)
    rows = (table.tbody or table).find_all("tr", recursive=False)
    return [_class(row, semester) for row in rows if row.find("td", class_="codigo")]


def _class(row: Tag, semester: str) -> Class:
    classroom = row.find("span", class_="local")
    if classroom is not None and classroom.b is not None:
        classroom.b.extract()  # the "Local:" label
    return Class(
        course_code=_text(row.find("td", class_="codigo")),
        course=_text(row.find("span", class_="componente")),
        teachers=tuple(_text(span) for span in row.find_all("span", class_="docente")),
        semester=semester,
        classroom=_text(classroom),
        schedule=_text(row.find("td", class_="horario")),
    )


def _semester(soup: BeautifulSoup) -> str:
    label = soup.find(string=lambda s: s and "Letivo:" in s)
    cell = label.find_parent("td") if label else None
    value = cell.find_next_sibling("td") if cell else None
    if value is None or value.strong is None:
        raise PageChangedError(PAGE, "no semester")
    return _text(value.strong)


def _text(tag: Tag | None) -> str:
    return " ".join(tag.get_text(" ").split()) if tag else ""
