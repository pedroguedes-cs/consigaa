import pytest

from modules.classes.scraper import semester_classes, semester_course_types


@pytest.fixture(autouse=True)
def forget_the_classes():
    """Each test starts with an empty cache: a new session may reuse the id of an old one, and so its key."""
    yield
    semester_classes.cache_clear()
    semester_course_types.cache_clear()
