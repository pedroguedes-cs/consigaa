"""The tool that gives the Student's absences in their Classes."""

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from modules.attendance.model import Attendance
from modules.attendance.scraper import semester_attendance
from modules.classes.names import UnknownClassError
from sigaa.errors import SigaaError
from sigaa.session import SigaaSession


def register(server: MCPServer, sigaa: SigaaSession) -> None:
    @server.tool(title="Frequência nas Turmas", annotations=ToolAnnotations(readOnlyHint=True))
    def get_attendance(class_name: str | None = None) -> list[Attendance]:
        """Gives the Student's absences ("Faltas") in one Class ("Turma") or in all Classes of the semester.

        class_name is the Class the Student asked about, in their own words
        ("cálculo 2", "LFA"); leave it out to get every Class. When it matches
        more than one Class, the error lists them: ask the Student which one.

        Counts are in class periods of 50 minutes: workload is the Class's
        "Carga Horária", recorded_periods the periods whose Attendance the
        Teacher recorded so far. absences is null when the Teacher has not
        recorded any Attendance yet, which is not the same as 0 absences.
        """
        try:
            return semester_attendance(sigaa, class_name)
        except (SigaaError, UnknownClassError) as error:
            raise ToolError(str(error)) from error
