import json
import re
from pathlib import Path

import anyio
from mcp import Client

from server import build_server

MCP = Path(__file__).parent.parent
manifest = json.loads((MCP / "manifest.json").read_text(encoding="utf-8"))
SITE_CONFIG = MCP.parent / "web" / "src" / "config" / "site.ts"


def test_asks_for_the_sigaa_username_and_password():
    fields = manifest["user_config"]
    assert fields["username"]["required"] and not fields["username"].get("sensitive")
    assert fields["password"]["required"] and fields["password"]["sensitive"]


def test_hands_the_credentials_to_the_startup_file():
    server = manifest["server"]
    assert server["type"] == "uv"
    assert (MCP / server["entry_point"]).is_file()
    assert server["mcp_config"]["env"] == {
        "SIGAA_USERNAME": "${user_config.username}",
        "SIGAA_PASSWORD": "${user_config.password}",
    }


def test_lists_every_tool_the_server_offers():
    async def tool_names():
        async with Client(build_server("", "")) as client:
            return {tool.name for tool in (await client.list_tools()).tools}

    assert {tool["name"] for tool in manifest["tools"]} == anyio.run(tool_names)


def test_every_tool_only_reads():
    async def tools():
        async with Client(build_server("", "")) as client:
            return (await client.list_tools()).tools

    assert all(tool.annotations and tool.annotations.read_only_hint for tool in anyio.run(tools))


def test_installs_only_what_the_server_needs():
    assert "--no-dev" in manifest["server"]["mcp_config"]["args"]


def test_the_site_shows_the_same_name_as_claude_desktop():
    site_name = re.search(r'^\s*name: "([^"]+)"', SITE_CONFIG.read_text(encoding="utf-8"), re.MULTILINE)
    assert site_name is not None, "web/src/config/site.ts no longer has a name"
    assert site_name[1] == manifest["display_name"]
