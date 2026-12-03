"""Tools about the Student's Classes."""

from typing import Protocol

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from consigaa.academic import Class
from consigaa.sigaa.errors import SigaaError


class ClassesSource(Protocol):
    def semester_classes(self) -> list[Class]: ...


def register(server: MCPServer, source: ClassesSource) -> None:
    @server.tool(title="Turmas do semestre")
    def list_classes() -> list[Class]:
        """Lists the Student's Classes ("Turmas") of the current semester in SIGAA.

        Each Class has its Course code and name ("Componente Curricular"), its
        Teachers ("Docentes"), the classroom ("Local") and the schedule ("Horário") in SIGAA's code, such as 24M34: weekdays
        (2 = Monday ... 7 = Saturday), shift (M morning, T afternoon, N night) and
        class periods of that shift, followed by the dates it applies to.
        """
        try:
            return source.semester_classes()
        except SigaaError as error:
            raise ToolError(str(error)) from error
