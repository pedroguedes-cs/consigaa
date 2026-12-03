import ast
from pathlib import Path

import pytest

MODULES = Path(__file__).parent.parent / "src" / "modules"
HTML_AND_HTTP = {"httpx", "bs4"}


def imported(path: Path) -> set[str]:
    names = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
    return names


@pytest.mark.parametrize("tool", sorted(MODULES.glob("*/tool.py")), ids=lambda p: p.parent.name)
def test_tools_never_touch_html_or_http(tool):
    assert not imported(tool) & HTML_AND_HTTP


def test_every_subject_module_has_a_model_a_reader_and_a_tool():
    # modules/sigaa is the connection the subject modules share, not a subject.
    for module in (p for p in MODULES.iterdir() if p.is_dir() and p.name not in {"__pycache__", "sigaa"}):
        assert {"model.py", "reader.py", "tool.py"} <= {f.name for f in module.iterdir()}, module.name
