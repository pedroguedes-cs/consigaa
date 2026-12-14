"""The tool that lists the Student's Classes."""

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from modules.classes.model import Class
from modules.classes.scraper import semester_classes
from sigaa.errors import SigaaError
from sigaa.session import SigaaSession


def register(server: MCPServer, sigaa: SigaaSession) -> None:
    @server.tool(title="Turmas do semestre", annotations=ToolAnnotations(readOnlyHint=True))
    def list_classes() -> list[Class]:
        """Lists the Student's Classes ("Turmas") of the current semester in SIGAA.

        Each Class has its Course code and name ("Componente Curricular"), its
        Teachers ("Docentes"), the classroom ("Local") and the schedule
        ("Horário") in SIGAA's code, such as 24M34: weekdays
        (2 = Monday ... 7 = Saturday), shift (M morning, T afternoon, N night) and
        class periods of that shift, followed by the dates it applies to.
        """
        try:
            return semester_classes(sigaa)
        except SigaaError as error:
            raise ToolError(str(error)) from error
