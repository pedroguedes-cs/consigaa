"""UFRN's Regulations (Resolução 016/2023-CONSEPE), as pure calculations."""

from dataclasses import dataclass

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
