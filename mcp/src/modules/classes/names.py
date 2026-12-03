"""Finds the Class the Student means by the name they use day to day, such as "cálculo 2"."""

import re
import unicodedata

ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7", "viii": "8", "ix": "9", "x": "10"}
# Left out of initials: "LFA" is LINGUAGENS FORMAIS E AUTÔMATOS.
LINKING_WORDS = {"a", "o", "e", "de", "da", "do", "das", "dos", "em", "na", "no", "para", "com"}


class UnknownClassError(Exception):
    """The name matches no Class, or more than one."""


def find_courses(asked: str, courses: list[str]) -> list[str]:
    """The one Course among `courses` that `asked` names."""
    words = _words(asked)
    exact = [course for course in courses if _words(course) == words]
    found = exact or [course for course in courses if _abbreviates(words, _words(course))]
    if len(found) == 1:
        return found
    options = "; ".join(found or courses)
    if found:
        raise UnknownClassError(f'"{asked}" matches more than one Class: {options}. Ask the Student which one')
    raise UnknownClassError(f'no Class of the semester matches "{asked}". The Classes are: {options}')


def _words(name: str) -> list[str]:
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return [ROMAN.get(word, word) for word in re.findall(r"[a-z]+|\d+", plain)]


def _abbreviates(asked: list[str], course: list[str]) -> bool:
    """Whether each asked word starts a word of the Course, in order, or the asked word is its initials."""
    if len(asked) == 1 and len(asked[0]) > 1:
        initials = "".join(word[0] for word in course if word not in LINKING_WORDS and not word.isdigit())
        if asked[0] == initials:
            return True
    remaining = iter(course)
    return bool(asked) and all(
        any(word == part if part.isdigit() else word.startswith(part) for word in remaining) for part in asked
    )
