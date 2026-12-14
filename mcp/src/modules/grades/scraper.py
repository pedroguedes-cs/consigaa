"""Reads the grades from each Class's "Ver Notas" page (Alunos > Ver Notas)."""

import re

from bs4 import BeautifulSoup, Tag

from modules.classes.names import find_courses
from modules.classes.scraper import open_class_menu, portal_courses
from modules.grades.model import Grades, UnitGrade
from sigaa.errors import PageChangedError
from sigaa.session import Browser, SigaaSession

PAGE = "the grades page"


def semester_grades(sigaa: SigaaSession, class_name: str | None = None) -> list[Grades]:
    """The grades in the Class that `class_name` names, or in every Class of the semester."""

    def path(browser: Browser) -> list[Grades]:
        courses = portal_courses(browser)
        if class_name and class_name.strip():
            courses = find_courses(class_name, courses)
        return [class_grades(course, open_class_menu(browser, course, "Ver Notas")) for course in courses]

    return sigaa.visit(path)


def class_grades(course: str, html: str) -> Grades:
    """The Unit grades that the Student's row of the "Ver Notas" table of the Class of `course` shows."""
    table = BeautifulSoup(html, "html.parser").find("table", class_="tabelaRelatorio")
    if table is None or table.thead is None or table.tbody is None:
        raise PageChangedError(PAGE, "no grades table")
    headers = [_text(th) for th in table.thead.find_all("th")]
    columns = {int(m.group(1)): i for i, h in enumerate(headers) if (m := re.fullmatch(r"Unid\. (\d)", h))}
    if not columns:
        raise PageChangedError(PAGE, "no Unit columns")
    row = table.tbody.find("tr")
    cells = row.find_all("td", recursive=False) if row else []
    if len(cells) != len(headers):
        raise PageChangedError(PAGE, "no row for the Student")
    units = tuple(UnitGrade(unit=unit, grade=_grade(_text(cells[i]))) for unit, i in sorted(columns.items()))
    return Grades.of(course, units)


def _grade(text: str) -> float | None:
    if text in ("", "-", "--"):
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        raise PageChangedError(PAGE, f"a grade that is not a number: {text}") from None


def _text(tag: Tag) -> str:
    return " ".join(tag.get_text(" ").split())
