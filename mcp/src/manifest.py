"""The facts manifest.json gives about consigaa itself, read from the copy packed with this code."""

import json
from pathlib import Path

MANIFEST = Path(__file__).parent.parent / "manifest.json"
_DATA = json.loads(MANIFEST.read_text(encoding="utf-8"))

# The name the Student sees in Claude Desktop.
NAME: str = _DATA["display_name"]


def installed_version() -> str:
    """The version Claude Desktop installed."""
    return _DATA["version"]
