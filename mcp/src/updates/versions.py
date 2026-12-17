"""How to tell a newer version."""

import re

VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")


def is_newer(latest: str, installed: str) -> bool:
    """Whether `latest`, a release tag such as v0.9.0, comes after `installed`; never when either is unreadable."""
    a, b = _numbers(latest), _numbers(installed)
    return a is not None and b is not None and a > b


def _numbers(version: str) -> tuple[int, int, int] | None:
    match = VERSION.fullmatch(version.strip())
    return None if match is None else (int(match[1]), int(match[2]), int(match[3]))
