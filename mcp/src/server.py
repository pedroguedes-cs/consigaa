"""Startup file: Claude Desktop runs this with the settings from the install screen."""

import os

import httpx
from mcp.server.mcpserver import MCPServer

import modules.announcements.tool
import modules.assessments.tool
import modules.attendance.tool
import modules.classes.tool
import modules.grades.tool
from sigaa.session import SigaaSession


def build_server(username: str, password: str, *, transport: httpx.BaseTransport | None = None) -> MCPServer:
    sigaa = SigaaSession(username, password, transport=transport)
    server = MCPServer("consigaa", instructions="Reads the Student's own academic data from UFRN's SIGAA. Read only.")
    modules.classes.tool.register(server, sigaa)
    modules.attendance.tool.register(server, sigaa)
    modules.announcements.tool.register(server, sigaa)
    modules.assessments.tool.register(server, sigaa)
    modules.grades.tool.register(server, sigaa)
    return server


if __name__ == "__main__":
    build_server(os.environ.get("SIGAA_USERNAME", ""), os.environ.get("SIGAA_PASSWORD", "")).run()
