"""The product's own facts. The name and version come from manifest.json, the file Claude Desktop reads."""

import json
from pathlib import Path

_MANIFEST = json.loads((Path(__file__).parent.parent / "manifest.json").read_text(encoding="utf-8"))

NAME: str = _MANIFEST["display_name"]
VERSION: str = _MANIFEST["version"]
GITHUB_REPO = "pedroguedes-cs/consigaa"
# The landing page, not the release page: its button and install steps are made for the Student.
DOWNLOAD_PAGE = "https://consigaa.pages.dev"
