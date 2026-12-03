"""Reads the student portal ("Portal do Discente")."""

import re

from bs4 import BeautifulSoup

from consigaa.sigaa.errors import PageChangedError

MENU_FORM = "menu:form_menu_discente"


def menu_form(html: str, action: str) -> dict[str, str]:
    """The fields the portal menu posts to open the item that runs `action`."""
    soup = BeautifulSoup(html, "html.parser")
    form = soup.find("form", id=MENU_FORM)
    if form is None:
        raise PageChangedError("the portal has no menu")
    item = re.search(r"'([^']*#\{\s*" + re.escape(action) + r"\s*\}[^']*)'", html)
    if item is None:
        raise PageChangedError(f"the portal menu has no {action}")
    fields = {field["name"]: field.get("value", "") for field in form.find_all("input") if field.get("name")}
    fields["jscook_action"] = item.group(1)
    return fields
