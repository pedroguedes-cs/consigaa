import pytest

from measure_session import main, measure


class Clock:
    def __init__(self):
        self.minutes = 0.0

    def sleep(self, seconds):
        self.minutes += seconds / 60


class FakeSession:
    """Expires after `timeout` idle minutes; every check counts as activity."""

    def __init__(self, clock, timeout):
        self.clock, self.timeout = clock, timeout
        self.last_activity = clock.minutes
        self.dead = False

    def is_alive(self):
        self.dead = self.dead or self.clock.minutes - self.last_activity > self.timeout
        self.last_activity = self.clock.minutes
        return not self.dead


def run(timeout, waits, resolution=5):
    clock = Clock()
    logins = []

    def start():
        logins.append(clock.minutes)
        return FakeSession(clock, timeout)

    return measure(start, waits, resolution=resolution, sleep=clock.sleep, log=lambda _: None), logins


def test_brackets_the_timeout_within_the_resolution():
    result, _ = run(timeout=33, waits=[5, 10, 20, 40, 80])
    assert result.alive_after <= 33 < result.dead_after
    assert result.dead_after - result.alive_after <= 5


def test_logs_in_again_after_each_expired_session():
    _, logins = run(timeout=33, waits=[5, 10, 20, 40, 80])
    assert len(logins) >= 2


def test_reports_when_the_session_outlives_every_wait():
    result, _ = run(timeout=500, waits=[5, 10])
    assert result.alive_after == 10 and result.dead_after is None
    assert "still alive after 10" in result.describe()


@pytest.mark.parametrize("env", [{"CI": "true"}, {"GITHUB_ACTIONS": "true"}])
def test_refuses_to_run_in_ci(monkeypatch, env):
    monkeypatch.setenv("SIGAA_USER", "user")
    monkeypatch.setenv("SIGAA_PASSWORD", "password")
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    assert main([]) == 2


def test_requires_credentials_from_the_environment(monkeypatch):
    for name in ["CI", "GITHUB_ACTIONS", "SIGAA_USER", "SIGAA_PASSWORD"]:
        monkeypatch.delenv(name, raising=False)
    assert main([]) == 2
