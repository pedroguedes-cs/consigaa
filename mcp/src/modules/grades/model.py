"""A Student's grades in a Class, by Unit, in the terms of GLOSSARY.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class UnitGrade:
    """The grade of one Unit, from 0 to 10; None while the Teacher has not posted it."""

    unit: int
    grade: float | None


@dataclass(frozen=True)
class Grades:
    """The Unit grades of the Student in one Class, and the Partial average of the posted ones."""

    course: str
    units: tuple[UnitGrade, ...]
    partial_average: float | None
    averaged_units: tuple[int, ...]

    @classmethod
    def of(cls, course: str, units: tuple[UnitGrade, ...]) -> "Grades":
        """The grades of `units`, with the Partial average of the Units whose grade is posted."""
        posted = [u for u in units if u.grade is not None]
        average = round(sum(u.grade for u in posted) / len(posted), 2) if posted else None
        return cls(course=course, units=units, partial_average=average, averaged_units=tuple(u.unit for u in posted))
