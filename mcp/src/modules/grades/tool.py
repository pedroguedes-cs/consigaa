"""The tool that gives the Student's grades by Unit in their Classes."""

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from modules.classes.names import UnknownClassError
from modules.grades.model import Grades
from modules.grades.scraper import semester_grades
from sigaa.errors import SigaaError
from sigaa.session import SigaaSession


def register(server: MCPServer, sigaa: SigaaSession) -> None:
    @server.tool(title="Notas por Unidade", annotations=ToolAnnotations(readOnlyHint=True))
    def get_grades(class_name: str | None = None) -> list[Grades]:
        """Gives the Student's grades by Unit ("Unidade") in one Class ("Turma") or in all Classes of the semester.

        class_name is the Class the Student asked about, in their own words
        ("cálculo 2", "LFA"); leave it out to get every Class. When it matches
        more than one Class, the error lists them: ask the Student which one.

        Each Unit grade goes from 0 to 10. grade is null when the Teacher has
        not posted that Unit's grade yet, which is not the same as a 0.
        partial_average is the simple average of the posted Unit grades only,
        and averaged_units lists which Units went into it: tell the Student so
        when some Units are still missing. It is null when no grade is posted.
        """
        try:
            return semester_grades(sigaa, class_name)
        except (SigaaError, UnknownClassError) as error:
            raise ToolError(str(error)) from error
