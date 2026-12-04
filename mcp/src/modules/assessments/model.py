"""An Assessment ("Avaliação") of a Class, in the terms of GLOSSARY.md."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Assessment:
    """A test or presentation the Teacher scheduled in the Class of `course`."""

    course: str
    date: date
    time_slot: str | None
    description: str
