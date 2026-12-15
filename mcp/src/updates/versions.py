"""consigaa's own version and how to tell a newer one."""

import json
import re
from pathlib import Path

MANIFEST = Path(__file__).parent.parent.parent / "manifest.json"
VERSION = re.compile(r"v?(\d+)\.(\d+)\.(\d+)")


def installed_version() -> str:
    """The version Claude Desktop installed, from the manifest packed with this code."""
    return json.loads(MANIFEST.read_text(encoding="utf-8"))["version"]


def is_newer(latest: str, installed: str) -> bool:
    """Whether `latest`, a release tag such as v0.9.0, comes after `installed`; never when either is unreadable."""
    a, b = _numbers(latest), _numbers(installed)
    return a is not None and b is not None and a > b


def _numbers(version: str) -> tuple[int, int, int] | None:
    match = VERSION.fullmatch(version.strip())
    return None if match is None else (int(match[1]), int(match[2]), int(match[3]))
