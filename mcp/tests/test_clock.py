from datetime import date, datetime, timezone

from sigaa import clock


class LateNightInLondon(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2026, 12, 3, 0, 30, tzinfo=timezone.utc).astimezone(tz)


def test_today_is_the_day_in_natal_not_on_the_students_computer(monkeypatch):
    monkeypatch.setattr(clock, "datetime", LateNightInLondon)

    assert clock.today() == date(2026, 12, 2)
