import pytest

from ufrn.regulations import AbsenceLimit, absence_limit


@pytest.mark.parametrize(
    ("workload", "absences", "expected"),
    [
        pytest.param(72, 6, AbsenceLimit(18, False, 12, False, False), id="60h Class, 25% is a whole number"),
        pytest.param(54, 2, AbsenceLimit(13, True, 11, False, False), id="45h Class, 13.5 rounds down to 13"),
        pytest.param(72, 13, AbsenceLimit(18, False, 5, False, False), id="13 of 18 is not near the limit yet"),
        pytest.param(72, 14, AbsenceLimit(18, False, 4, True, False), id="14 of 18 is near the limit"),
        pytest.param(72, 18, AbsenceLimit(18, False, 0, True, False), id="exactly at the limit is near, not over"),
        pytest.param(72, 20, AbsenceLimit(18, False, 0, False, True), id="absences above the limit"),
        pytest.param(
            72, None, AbsenceLimit(18, False, None, False, False), id="Attendance not recorded: limit, no count"
        ),
        pytest.param(36, 0, AbsenceLimit(9, False, 9, False, False), id="30h Class, no absences"),
    ],
)
def test_absence_limit_of_an_in_person_class(workload, absences, expected):
    assert absence_limit(workload, absences, "MÓDULO") == expected


def test_a_disciplina_gets_the_same_limit_as_a_modulo():
    assert absence_limit(72, 6, "DISCIPLINA") == absence_limit(72, 6, "MÓDULO")


@pytest.mark.parametrize("course_type", ["ATIVIDADE", "BLOCO", ""])
def test_courses_outside_the_regulations_get_no_calculation(course_type):
    assert absence_limit(72, 6, course_type) is None
