"""Reads the Attendance from each Class's "Frequência" page (Alunos > Frequência)."""

import re

from bs4 import BeautifulSoup

from modules.attendance.model import Attendance
from modules.classes.names import find_courses
from modules.classes.scraper import open_class_menu, portal_courses, semester_course_types
from sigaa.errors import PageChangedError
from sigaa.session import Browser, SigaaSession

PAGE = "the Attendance page"


def semester_attendance(sigaa: SigaaSession, class_name: str | None = None) -> list[Attendance]:
    """The Attendance in the Class that `class_name` names, or in every Class of the semester."""
    types = semester_course_types(sigaa)

    def path(browser: Browser) -> list[Attendance]:
        courses = portal_courses(browser)
        if class_name and class_name.strip():
            courses = find_courses(class_name, courses)
        return [
            class_attendance(course, _course_type(types, course), open_class_menu(browser, course, "Frequência"))
            for course in courses
        ]

    return sigaa.visit(path)


def class_attendance(course: str, course_type: str, html: str) -> Attendance:
    """The Attendance that the "Mapa de Frequências" of the Class of `course`, of type `course_type`, shows."""
    text = " ".join(BeautifulSoup(html, "html.parser").get_text(" ").split())
    if "Mapa de Frequências" not in text:
        raise PageChangedError(PAGE, "no Attendance map")
    workload = _count(text, "Número de Aulas definidas pela CH do Componente:")
    if workload is None:
        raise PageChangedError(PAGE, "no Workload")
    recorded = _count(text, "Número de Aulas com Registro de Frequência:")
    if recorded is None:
        raise PageChangedError(PAGE, "no count of recorded class periods")
    if recorded == 0:
        return Attendance.of(course, course_type, workload, recorded_periods=0, absences=None)
    present = _count(text, "Presenças Registradas:")
    if present is None:
        raise PageChangedError(PAGE, "no count of presences")
    return Attendance.of(course, course_type, workload, recorded_periods=recorded, absences=recorded - present)


def _course_type(types: dict[str, str], course: str) -> str:
    if course not in types:
        raise PageChangedError("the enrollment certificate", f"no Class {course}")
    return types[course]


def _count(text: str, label: str) -> int | None:
    found = re.search(re.escape(label) + r"\s*(\d+)", text)
    return int(found.group(1)) if found else None
