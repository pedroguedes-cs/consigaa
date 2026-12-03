"""Assembles the MCP server: SIGAA session, Institution and each subject's tools."""

import httpx
from mcp.server.mcpserver import MCPServer

from institutions import Institution
from institutions.ufrn import UFRN
import modules.classes.tool
from sigaa.reader import SigaaReader


def build_server(
    username: str,
    password: str,
    *,
    institution: Institution = UFRN,
    transport: httpx.BaseTransport | None = None,
) -> MCPServer:
    reader = SigaaReader(institution, username, password, transport=transport)
    server = MCPServer(
        "consigaa",
        instructions=f"Reads the Student's own academic data from {institution.name}'s SIGAA. Read only.",
    )
    modules.classes.tool.register(server, reader)
    return server
