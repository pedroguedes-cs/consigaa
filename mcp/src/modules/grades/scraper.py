"""Reads the grades from each Class's "Ver Notas" page (Alunos > Ver Notas)."""

import re

from bs4 import BeautifulSoup, Tag

from modules.attendance.scraper import class_attendance
from modules.classes.names import find_courses
from modules.classes.scraper import course_type_of, open_class_menu, portal_courses, semester_course_types
from modules.grades.model import Grades, UnitGrade
from sigaa.errors import PageChangedError
from sigaa.session import Browser, SigaaSession

PAGE = "the grades page"


def semester_grades(sigaa: SigaaSession, class_name: str | None = None) -> list[Grades]:
    """The grades in the Class that `class_name` names, or in every Class of the semester.

    Each Class's Attendance is read too: over the absence limit fails the Class, whatever the grades.
    """
    types = semester_course_types(sigaa)

    def path(browser: Browser) -> list[Grades]:
        courses = portal_courses(browser)
        if class_name and class_name.strip():
            courses = find_courses(class_name, courses)
        return [_grades(browser, course, course_type_of(types, course)) for course in courses]

    return sigaa.visit(path)


def _grades(browser: Browser, course: str, course_type: str) -> Grades:
    attendance = class_attendance(course, course_type, open_class_menu(browser, course, "Frequência"))
    over = attendance.absence_limit is not None and attendance.absence_limit.over_limit
    return class_grades(course, course_type, open_class_menu(browser, course, "Ver Notas"), over)


def class_grades(course: str, course_type: str, html: str, over_absence_limit: bool) -> Grades:
    """The grades that the Student's row of the "Ver Notas" table of the Class of `course` shows."""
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
    make_up = _grade(_text(cells[headers.index("Reposição")])) if "Reposição" in headers else None
    return Grades.of(course, course_type, units, make_up, over_absence_limit)


def _grade(text: str) -> float | None:
    if text in ("", "-", "--"):
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        raise PageChangedError(PAGE, f"a grade that is not a number: {text}") from None


def _text(tag: Tag) -> str:
    return " ".join(tag.get_text(" ").split())
