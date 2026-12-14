"""Reads the Classes: from the enrollment certificate ("Atestado de Matrícula"), and the way into each one."""

import threading
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag
from cachetools import TTLCache, cached

from modules.classes.model import Class
from sigaa.errors import NoClassesFoundError, PageChangedError
from sigaa.forms import link_fields
from sigaa.session import PORTAL_URL, Browser, SigaaSession

PAGE = "the enrollment certificate"
# The certificate changes a few times a semester, and every tool needs it.
KEPT_FOR = 6 * 60 * 60


@cached(TTLCache(maxsize=1, ttl=KEPT_FOR), lock=threading.Lock())
def semester_classes(sigaa: SigaaSession) -> list[Class]:
    """The Classes of the semester, opening the certificate from the portal menu."""
    return sigaa.open_portal_menu("portalDiscente.atestadoMatricula", enrolled_classes)


def enrolled_classes(html: str) -> list[Class]:
    """The Classes the Student is enrolled in, as the certificate lists them."""
    soup = BeautifulSoup(html, "html.parser")
    rows = _rows(soup)
    semester = _semester(soup)
    return [_class(row, semester) for row in rows]


@cached(TTLCache(maxsize=1, ttl=KEPT_FOR), lock=threading.Lock())
def semester_course_types(sigaa: SigaaSession) -> dict[str, str]:
    """The type of each Course of the semester ("DISCIPLINA", "MÓDULO", "ATIVIDADE"...), by Course name."""
    return sigaa.open_portal_menu("portalDiscente.atestadoMatricula", enrolled_course_types)


def enrolled_course_types(html: str) -> dict[str, str]:
    """The "Tipo" the certificate gives each Course, by Course name."""
    types = {}
    for row in _rows(BeautifulSoup(html, "html.parser")):
        label = row.find("span", class_="tipoComponente")
        if label is None or label.b is None:
            raise PageChangedError(PAGE, "a Class without a type")
        label.b.extract()  # the "Tipo:" label
        words = _text(label).split()
        types[_text(row.find("span", class_="componente"))] = words[0] if words else ""
    return types


def course_type_of(types: dict[str, str], course: str) -> str:
    """The type of `course` in `types`, as `semester_course_types` gives them."""
    if course not in types:
        raise PageChangedError(PAGE, f"no Class {course}")
    return types[course]


def _rows(soup: BeautifulSoup) -> list[Tag]:
    """The certificate's Class rows. An empty semester was never recorded, so reading none is not taken as one."""
    table = soup.find("table", id="matriculas")
    rows = [row for row in (table.tbody or table).find_all("tr", recursive=False) if row.find("td")] if table else []
    classes = [row for row in rows if row.find("td", class_="codigo")]
    if not classes:
        raise NoClassesFoundError()
    if len(classes) < len(rows):
        raise PageChangedError(PAGE, "a Class without a Course code")
    return classes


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


def open_class_menu(browser: Browser, course: str, item: str) -> str:
    """The page that the menu item `item` (such as "Frequência") opens inside the Class of `course`."""
    entries = {name: fields for name, fields in _portal_classes(browser.get(PORTAL_URL))}
    if course not in entries:
        raise PageChangedError("the student portal", f"no Class {course}")
    class_page = browser.submit(PORTAL_URL, entries[course])
    menu = BeautifulSoup(class_page, "html.parser").find("form", id="formMenu")
    if menu is None or not menu.get("action"):
        raise PageChangedError("the Class page", "no menu")
    for link in menu.find_all("a"):
        fields = link_fields(menu, link)
        if fields is not None and _text(link) == item:
            return browser.submit(urljoin(PORTAL_URL, menu["action"]), fields)
    raise PageChangedError("the Class page", f"the menu has no {item}")


def portal_courses(browser: Browser) -> list[str]:
    """The Courses of the Classes listed in "Turmas do Semestre" on the student portal."""
    courses = [name for name, _ in _portal_classes(browser.get(PORTAL_URL))]
    if not courses:
        # An empty semester was never recorded, so a portal without Classes may be one SIGAA changed.
        raise NoClassesFoundError()
    return courses


def _portal_classes(html: str) -> list[tuple[str, dict[str, str]]]:
    """Each Class in "Turmas do Semestre", with the fields its link posts to open it."""
    panel = BeautifulSoup(html, "html.parser").find("div", id="turmas-portal")
    if panel is None:
        return []
    classes = []
    for form in panel.find_all("form", id=lambda i: i and i.startswith("form_acessarTurmaVirtual")):
        link = form.find("a")
        fields = link_fields(form, link) if link else None
        if fields is None or "frontEndIdTurma" not in fields:
            raise PageChangedError("the student portal", "a Class without a link")
        classes.append((_text(link), fields))
    return classes
