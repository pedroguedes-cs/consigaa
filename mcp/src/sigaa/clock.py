"""SIGAA's dates and times: Natal time, written dd/mm/yyyy."""

from datetime import date, datetime, timedelta, timezone

from sigaa.errors import PageChangedError

# Brazil has had no daylight saving time since 2019, and a fixed offset needs no tzdata on Windows.
SIGAA_TIME = timezone(timedelta(hours=-3))


def today() -> date:
    """Today in Natal, where SIGAA's days start and end, whatever the clock of the Student's computer says."""
    return datetime.now(SIGAA_TIME).date()


def read_date(value: str, page: str) -> date:
    """A date as SIGAA writes it on `page`, such as 24/11/2026."""
    return _read(value, "%d/%m/%Y", page).date()


def read_datetime(value: str, page: str) -> datetime:
    """A date and time as SIGAA writes it on `page`, such as 24/11/2026 11:41, in Natal time."""
    return _read(value, "%d/%m/%Y %H:%M", page)


def _read(value: str, layout: str, page: str) -> datetime:
    try:
        return datetime.strptime(value, layout).replace(tzinfo=SIGAA_TIME)
    except ValueError as error:
        raise PageChangedError(page, f"a date that is not {layout}: {value}") from error
