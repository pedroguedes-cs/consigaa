"""The Student's academic life, in the terms of GLOSSARY.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Class:
    """One offering of a Course that the Student takes this semester."""

    course: str
    semester: str
    classroom: str
    schedule: str
