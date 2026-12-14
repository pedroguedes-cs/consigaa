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
        make_up_grade is the Make-up exam ("Reposição") grade, null until posted.

        outlook applies UFRN's Regulations (Resolução 016/2023-CONSEPE) to say
        the Student's probable Outcome and the grade they need to pass:
        - units_in_progress: some Unit grades are still missing.
          needed_in_remaining_units is the grade needed in each Unit left for
          direct approval (Partial average of 6,0 or more and every Unit 4,0
          or more), rounded up to 1 decimal. When it is null, direct approval
          is out of reach: a Unit is below 4,0 or more than 10 would be needed,
          so the Student will depend on the Make-up exam.
        - approved: the grades pass the Class, directly or after the Make-up exam.
        - make_up_exam: not directly approved, but the Make-up exam can still
          pass the Student. It replaces the lowest Unit grade, and the Student
          passes with a Final average of 5,0 or more and 4,0 or more in it.
          needed_in_make_up is the grade needed in it.
        - failed: no chance left by the grades, such as a Partial average
          below 3,0, which does not allow the Make-up exam.
        - failed_by_absences: more absences than the Regulations allow, which
          fails the Class whatever the grades.
        This is the probable Outcome by the Regulations, not what SIGAA
        records: say so. outlook is null for Courses the Regulations'
        calculation does not cover, such as internships and final papers:
        give the grades without a calculation and say so.
        """
        try:
            return semester_grades(sigaa, class_name)
        except (SigaaError, UnknownClassError) as error:
            raise ToolError(str(error)) from error
