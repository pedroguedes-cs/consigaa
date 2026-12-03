"""Assembles the MCP server: SIGAA reader, Institution and tools."""

import httpx
from mcp.server.mcpserver import MCPServer

from consigaa.institutions import Institution
from consigaa.institutions.ufrn import UFRN
from consigaa.sigaa.reader import SigaaReader
from consigaa.tools import classes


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
    classes.register(server, reader)
    return server
