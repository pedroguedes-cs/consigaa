"""Reads the Announcements from each Class's "Notícias" page (Turma > Notícias), opening each one for its text."""

import re
from datetime import date, datetime, timedelta, timezone
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from modules.announcements.model import Announcement
from modules.classes.names import find_courses
from modules.classes.reader import open_class_menu, portal_courses, semester_classes
from sigaa.errors import PageChangedError
from sigaa.forms import link_fields
from sigaa.session import PORTAL_URL, Browser, SigaaSession

LIST = "the Announcements list"
OPENED = "an Announcement"
# SIGAA shows Natal time; Brazil has had no daylight saving time since 2019.
SIGAA_TIME = timezone(timedelta(hours=-3))
TEXT_START = "<announcement-text>"
TEXT_END = "</announcement-text>"
# Any spelling of the markers a model might still read as one: case, spaces, a closing slash.
_MARKER = re.compile(r"<\s*/?\s*announcement-text\s*/?\s*>", re.I)


def semester_announcements(
    sigaa: SigaaSession, class_name: str | None = None, since: date | None = None
) -> list[Announcement]:
    """The Announcements posted on or after `since` to the Class that `class_name` names, or to every Class."""
    teachers = {found.course: found.teachers for found in semester_classes(sigaa)}

    def path(browser: Browser) -> list[Announcement]:
        courses = portal_courses(browser)
        if class_name and class_name.strip():
            courses = find_courses(class_name, courses)
        found = []
        for course in courses:
            url, links = announcement_links(open_class_menu(browser, course, "Notícias"), since)
            for fields in links:
                found.append(announcement(course, teachers.get(course, ()), browser.submit(url, fields)))
        return sorted(found, key=lambda a: a.posted_at, reverse=True)

    return sigaa.visit(path)


def announcement_links(html: str, since: date | None = None) -> tuple[str, list[dict[str, str]]]:
    """Where to post, and what, to open each Announcement the list shows as posted on or after `since`."""
    form = _list_form(html)
    url = urljoin(PORTAL_URL, str(form["action"]))
    table = form.find("table", class_="listing")
    if table is None:
        # A Class without Announcements was not recorded; it is taken to have no table.
        return url, []
    links = []
    for row in (table.tbody or table).find_all("tr", recursive=False):
        cells = row.find_all("td", recursive=False)
        link = row.find("a")
        fields = link_fields(form, link) if link else None
        if len(cells) < 2 or fields is None or "id" not in fields:
            raise PageChangedError(LIST, "an Announcement without a date or a link")
        if since is None or _parse(_text(cells[1]), "%d/%m/%Y", LIST).date() >= since:
            links.append(fields)
    return url, links


def announcement(course: str, teachers: tuple[str, ...], html: str) -> Announcement:
    """The Announcement that the "Visualização de Notícia" page shows."""
    soup = BeautifulSoup(html, "html.parser")
    fields = {_text(label).rstrip(":"): label.find_next_sibling("span") for label in soup.select("ul.form li > label")}
    body = soup.find("td", class_="conteudoNoticia")
    if fields.get("Título") is None or fields.get("Data") is None or body is None:
        raise PageChangedError(OPENED, "no title, date or text")
    return Announcement(
        course=course,
        teachers=teachers,
        title=_MARKER.sub("", _text(fields["Título"])),
        posted_at=_parse(_text(fields["Data"]), "%d/%m/%Y %H:%M", OPENED).replace(tzinfo=SIGAA_TIME),
        text=_third_party(_paragraphs(body)),
    )


def _list_form(html: str) -> Tag:
    soup = BeautifulSoup(html, "html.parser")
    legend = next((tag for tag in soup.find_all("legend") if _text(tag) == "Notícias"), None)
    form = legend.find_parent("form") if legend else None
    if form is None or not form.get("action"):
        raise PageChangedError(LIST, "no Announcements form")
    return form


def _paragraphs(body: Tag) -> str:
    for br in body.find_all("br"):
        br.replace_with("\n")
    for block in body.find_all(["p", "div", "li"]):
        block.append("\n")
    lines = (" ".join(line.split()) for line in body.get_text().splitlines())
    return "\n".join(line for line in lines if line)


def _third_party(text: str) -> str:
    """The Teacher's text between markers that the text itself cannot close."""
    text = _MARKER.sub("", text)
    return f"{TEXT_START}\n{text}\n{TEXT_END}"


def _parse(value: str, layout: str, page: str) -> datetime:
    try:
        return datetime.strptime(value, layout)
    except ValueError as error:
        raise PageChangedError(page, f"a date that is not {layout}: {value}") from error


def _text(tag: Tag | None) -> str:
    return " ".join(tag.get_text(" ").split()) if tag else ""
