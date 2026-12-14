"""A Student's Attendance ("Frequência") in a Class, in the terms of GLOSSARY.md."""

from dataclasses import dataclass

from ufrn.regulations import AbsenceLimit, absence_limit


@dataclass(frozen=True)
class Attendance:
    """The absences of the Student in one Class, in class periods of 50 minutes, and how many the Regulations allow."""

    course: str
    workload: int
    recorded_periods: int
    absences: int | None
    absence_limit: AbsenceLimit | None

    @classmethod
    def of(cls, course: str, course_type: str, workload: int, recorded_periods: int, absences: int | None) -> "Attendance":
        """The Attendance read from SIGAA, with the absence limit of the Regulations for a Course of `course_type`."""
        return cls(
            course=course,
            workload=workload,
            recorded_periods=recorded_periods,
            absences=absences,
            absence_limit=absence_limit(workload, absences, course_type),
        )
