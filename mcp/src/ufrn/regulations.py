"""UFRN's Regulations (Resolução 016/2023-CONSEPE), as pure calculations."""

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Literal

# The Course types ("Tipo" on the enrollment certificate) the Regulations' calculations cover:
# in-person Courses. Activities such as internships and final papers ("ATIVIDADE") get none.
CALCULATED_TYPES = frozenset({"DISCIPLINA", "MÓDULO"})


@dataclass(frozen=True)
class AbsenceLimit:
    """How many absences the Student may have in a Class, in class periods of 50 minutes."""

    limit: int
    rounded_down: bool
    absences_left: int | None
    near_limit: bool
    over_limit: bool


def absence_limit(workload: int, absences: int | None, course_type: str) -> AbsenceLimit | None:
    """The absences a Student may have in a Class of `workload` periods: at most 25% of it, rounded down.

    The Student must attend 75% of the Workload. `absences` is None when no Attendance is recorded yet.
    Near the limit means 3/4 of the allowed absences or more, without going over. None when the
    Regulations do not calculate for this `course_type`.
    """
    if course_type not in CALCULATED_TYPES:
        return None
    limit = workload // 4
    rounded_down = workload % 4 != 0
    if absences is None:
        return AbsenceLimit(limit, rounded_down, None, False, False)
    over = absences > limit
    near = not over and 4 * absences >= 3 * limit
    return AbsenceLimit(limit, rounded_down, max(limit - absences, 0), near, over)


# Grades, from 0 to 10.
DIRECT_APPROVAL_AVERAGE = 6.0
MINIMUM_UNIT_GRADE = 4.0
MAKE_UP_MINIMUM_AVERAGE = 3.0
FINAL_APPROVAL_AVERAGE = 5.0
MINIMUM_MAKE_UP_GRADE = 4.0
TOP_GRADE = 10.0


@dataclass(frozen=True)
class GradeOutlook:
    """Where the Student stands in a Class by the grades so far, and the grade they need to pass.

    The get_grades tool describes each outcome and field to Claude.
    """

    outcome: Literal["units_in_progress", "approved", "make_up_exam", "failed", "failed_by_absences"]
    needed_in_remaining_units: float | None
    needed_in_make_up: float | None


def grade_outlook(
    unit_grades: Sequence[float | None], make_up_grade: float | None, over_absence_limit: bool, course_type: str
) -> GradeOutlook | None:
    """What the Student needs to pass a Class with these Unit grades (None while not posted).

    Direct approval: Partial average of 6,0 or more and every Unit 4,0 or more. Otherwise the
    Make-up exam, allowed with 75% Attendance and a Partial average of 3,0 or more (no minimum in a
    Class of 1 Unit), replaces the lowest Unit grade: the Student passes with a Final average of 5,0
    or more and 4,0 or more in the Make-up exam. Over the absence limit fails the Class, whatever
    the grades. None when the Regulations do not calculate for this `course_type`.
    """
    if course_type not in CALCULATED_TYPES or not unit_grades:
        return None
    if over_absence_limit:
        return GradeOutlook("failed_by_absences", None, None)
    units = len(unit_grades)
    posted = [grade for grade in unit_grades if grade is not None]
    total = sum(posted)
    if len(posted) < units:
        needed = max(MINIMUM_UNIT_GRADE, (DIRECT_APPROVAL_AVERAGE * units - total) / (units - len(posted)))
        reachable = min(posted, default=TOP_GRADE) >= MINIMUM_UNIT_GRADE and _at_most_top(needed)
        return GradeOutlook("units_in_progress", _round_up(needed) if reachable else None, None)
    average = _without_float_error(total / units)
    if average >= DIRECT_APPROVAL_AVERAGE and min(posted) >= MINIMUM_UNIT_GRADE:
        return GradeOutlook("approved", None, None)
    if units > 1 and average < MAKE_UP_MINIMUM_AVERAGE:
        return GradeOutlook("failed", None, None)
    kept = total - min(posted)
    if make_up_grade is not None:
        final = _without_float_error((kept + make_up_grade) / units)
        passed = final >= FINAL_APPROVAL_AVERAGE and make_up_grade >= MINIMUM_MAKE_UP_GRADE
        return GradeOutlook("approved" if passed else "failed", None, None)
    needed = max(MINIMUM_MAKE_UP_GRADE, FINAL_APPROVAL_AVERAGE * units - kept)
    if not _at_most_top(needed):
        return GradeOutlook("failed", None, None)
    return GradeOutlook("make_up_exam", None, _round_up(needed))


def _without_float_error(value: float) -> float:
    """`value` without the float error of sums such as 5,5 + 6,5 + 6,0."""
    return round(value, 6)


def _at_most_top(grade: float) -> bool:
    return _without_float_error(grade) <= TOP_GRADE


def _round_up(grade: float) -> float:
    """`grade` rounded up to 1 decimal, as SIGAA posts grades, so it is always enough."""
    return math.ceil(_without_float_error(grade * 10)) / 10
