"""Reads the student portal ("Portal do Discente")."""

from bs4 import BeautifulSoup, Tag

from consigaa.academic import Class
from consigaa.sigaa.errors import PageChangedError


def semester_classes(html: str) -> list[Class]:
    """The Classes listed under "Turmas do Semestre"."""
    panel = BeautifulSoup(html, "html.parser").find(id="turmas-portal")
    if panel is None:
        raise PageChangedError('the portal has no "Turmas do Semestre" panel')
    table = next(
        (t for t in panel.find_all("table") if "Componente Curricular" in _text(t.find("thead"))),
        None,
    )
    if table is None:
        raise PageChangedError('"Turmas do Semestre" has no Classes table')

    classes = []
    semester = ""
    for row in table.find("tbody").find_all("tr", recursive=False):
        cells = row.find_all("td", recursive=False)
        if len(cells) == 1:
            # A heading row names the semester; the hidden rows after each Class are empty.
            semester = _text(cells[0]) or semester
        elif row.find("td", class_="descricao"):
            course, classroom, schedule = (_text(cell) for cell in cells[:3])
            classes.append(Class(course=course, semester=semester, classroom=classroom, schedule=schedule))
    return classes


def _text(tag: Tag | None) -> str:
    return " ".join(tag.get_text(" ").split()) if tag else ""
