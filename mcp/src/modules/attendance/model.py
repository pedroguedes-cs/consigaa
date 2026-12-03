"""A Student's Attendance ("Frequência") in a Class, in the terms of GLOSSARY.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Attendance:
    """The absences of the Student in one Class, in class periods of 50 minutes."""

    course: str
    workload: int
    recorded_periods: int
    absences: int | None
