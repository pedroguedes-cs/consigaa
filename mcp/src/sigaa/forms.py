"""The fields SIGAA's JSF forms post, read from the page that holds them."""

import re

from bs4 import Tag

# A JSF link posts its form with extra fields: jsfcljs(form, {'name':'value', ...}, target).
_LINK_FIELDS = re.compile(r"jsfcljs\([^{]*\{([^}]*)\}")
_FIELD = re.compile(r"'([^']*)'\s*:\s*'([^']*)'")


def input_values(form: Tag) -> dict[str, str]:
    return {field["name"]: field.get("value", "") for field in form.find_all("input") if field.get("name")}


def link_fields(form: Tag, link: Tag) -> dict[str, str] | None:
    """What clicking `link` posts: the form's inputs plus the link's own fields, or None if it is not a JSF link."""
    found = _LINK_FIELDS.search(link.get("onclick", ""))
    if found is None:
        return None
    return input_values(form) | dict(_FIELD.findall(found.group(1)))
