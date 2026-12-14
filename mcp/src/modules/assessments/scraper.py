"""Reads the Assessments from each Class's "Avaliações" page (Atividades > Avaliações)."""

from datetime import date

from bs4 import BeautifulSoup, Tag

from modules.assessments.model import Assessment
from modules.classes.names import find_courses
from modules.classes.scraper import open_class_menu, portal_courses
from sigaa.clock import read_date
from sigaa.errors import PageChangedError
from sigaa.session import Browser, SigaaSession

PAGE = "the Assessments page"


def upcoming_assessments(sigaa: SigaaSession, today: date, class_name: str | None = None) -> list[Assessment]:
    """The Assessments from `today` on, in the Class that `class_name` names or in every Class, by date."""

    def path(browser: Browser) -> list[Assessment]:
        courses = portal_courses(browser)
        if class_name and class_name.strip():
            courses = find_courses(class_name, courses)
        return [
            assessment
            for course in courses
            for assessment in class_assessments(course, open_class_menu(browser, course, "Avaliações"))
        ]

    found = sigaa.visit(path)
    return sorted((a for a in found if a.date >= today), key=lambda a: (a.date, a.time_slot or ""))


def class_assessments(course: str, html: str) -> list[Assessment]:
    """Every Assessment that the "Datas de Avaliações" of the Class of `course` lists."""
    soup = BeautifulSoup(html, "html.parser")
    legend = soup.find("legend", string=lambda s: s and "Datas de Avaliações" in s)
    if legend is None:
        raise PageChangedError(PAGE, "no Assessment dates")
    box = legend.find_parent("fieldset")
    if box is None:
        raise PageChangedError(PAGE, "no box around the Assessment dates")
    table = box.find("table", class_="listing")
    if table is None:
        return []
    return [_assessment(course, row) for row in (table.tbody or table).find_all("tr", recursive=False)]


def _assessment(course: str, row: Tag) -> Assessment:
    cells = [" ".join(cell.get_text(" ").split()) for cell in row.find_all("td", recursive=False)]
    if len(cells) < 3:
        raise PageChangedError(PAGE, "an Assessment row without date, time and description")
    return Assessment(course=course, date=read_date(cells[0], PAGE), time_slot=cells[1] or None, description=cells[2])
