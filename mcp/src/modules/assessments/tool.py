"""The tool that gives the Student's upcoming Assessments."""

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

from modules.assessments.model import Assessment
from modules.assessments.scraper import upcoming_assessments
from modules.classes.names import UnknownClassError
from sigaa import clock
from sigaa.errors import SigaaError
from sigaa.session import SigaaSession


def register(server: MCPServer, sigaa: SigaaSession) -> None:
    @server.tool(title="Próximas Avaliações", annotations=ToolAnnotations(readOnlyHint=True))
    def get_assessments(class_name: str | None = None) -> list[Assessment]:
        """Gives the Student's upcoming Assessments ("Avaliações"), from today on, ordered by date.

        class_name is the Class ("Turma") the Student asked about, in their own
        words ("cálculo 2", "LFA"); leave it out to get every Class. When it
        matches more than one Class, the error lists them: ask the Student which one.

        These are the dates the Teacher put in the Class's "Avaliações" page.
        time_slot is in SIGAA's code, such as M34 (M morning, T afternoon,
        N night, then the class periods of that shift), and null when SIGAA has
        none. SIGAA does not give where an Assessment takes place; the Class's
        classroom from list_classes is only where the Class usually meets.
        An empty list means no upcoming Assessment is in SIGAA, not that there
        is none: Teachers may announce dates elsewhere.
        """
        try:
            return upcoming_assessments(sigaa, clock.today(), class_name)
        except (SigaaError, UnknownClassError) as error:
            raise ToolError(str(error)) from error
