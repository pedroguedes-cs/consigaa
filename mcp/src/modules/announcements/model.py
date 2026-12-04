"""An Announcement ("Notícia") of a Class, in the terms of GLOSSARY.md."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Announcement:
    """A message a Teacher posted to a Class. Its text is written by a third party."""

    course: str
    teachers: tuple[str, ...]
    title: str
    posted_at: datetime
    text: str
