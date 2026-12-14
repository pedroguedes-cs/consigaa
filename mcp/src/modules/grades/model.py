"""A Student's grades in a Class, by Unit, in the terms of GLOSSARY.md."""

from dataclasses import dataclass

from ufrn.regulations import GradeOutlook, grade_outlook


@dataclass(frozen=True)
class UnitGrade:
    """The grade of one Unit, from 0 to 10; None while the Teacher has not posted it."""

    unit: int
    grade: float | None


@dataclass(frozen=True)
class Grades:
    """The grades of the Student in one Class, the Partial average of the posted ones and what the Regulations make of them."""

    course: str
    units: tuple[UnitGrade, ...]
    make_up_grade: float | None
    partial_average: float | None
    averaged_units: tuple[int, ...]
    outlook: GradeOutlook | None

    @classmethod
    def of(
        cls,
        course: str,
        course_type: str,
        units: tuple[UnitGrade, ...],
        make_up_grade: float | None,
        over_absence_limit: bool,
    ) -> "Grades":
        """The grades read from SIGAA, with the Partial average of the posted Units and the Regulations' outlook."""
        posted = [u for u in units if u.grade is not None]
        average = round(sum(u.grade for u in posted) / len(posted), 2) if posted else None
        return cls(
            course=course,
            units=units,
            make_up_grade=make_up_grade,
            partial_average=average,
            averaged_units=tuple(u.unit for u in posted),
            outlook=grade_outlook([u.grade for u in units], make_up_grade, over_absence_limit, course_type),
        )
