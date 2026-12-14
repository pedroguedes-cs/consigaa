import pytest

from ufrn.regulations import AbsenceLimit, GradeOutlook, absence_limit, grade_outlook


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


@pytest.mark.parametrize(
    ("units", "make_up", "expected"),
    [
        pytest.param((None, None, None), None, GradeOutlook("units_in_progress", 6.0, None), id="no grade yet: 6,0 in each Unit"),
        pytest.param((7.0, 5.0, None), None, GradeOutlook("units_in_progress", 6.0, None), id="2 Units posted, 6,0 in the last"),
        pytest.param((9.0, 9.0, None), None, GradeOutlook("units_in_progress", 4.0, None), id="never less than 4,0 in a Unit"),
        pytest.param((4.2, None, None), None, GradeOutlook("units_in_progress", 6.9, None), id="2 Units left share what is missing"),
        pytest.param((5.0, 5.0, None), None, GradeOutlook("units_in_progress", 8.0, None), id="what is missing in the last Unit"),
        pytest.param((5.5, 5.0, None), None, GradeOutlook("units_in_progress", 7.5, None), id="needed grade rounds up to 1 decimal"),
        pytest.param((3.5, 9.0, None), None, GradeOutlook("units_in_progress", None, None), id="a Unit below 4,0: no direct approval"),
        pytest.param((1.0, 1.0, None), None, GradeOutlook("units_in_progress", None, None), id="more than 10 needed: no direct approval"),
        pytest.param((6.0, 6.0, 6.0), None, GradeOutlook("approved", None, None), id="direct approval at exactly 6,0"),
        pytest.param((10.0, 9.0, 3.5), None, GradeOutlook("make_up_exam", None, 4.0), id="average 7,5 with a Unit below 4,0"),
        pytest.param((5.0, 5.0, 5.0), None, GradeOutlook("make_up_exam", None, 5.0), id="Make-up replaces the lowest grade"),
        pytest.param((2.0, 4.0, 3.0), None, GradeOutlook("make_up_exam", None, 8.0), id="average exactly 3,0 allows the Make-up"),
        pytest.param((2.0, 4.0, 2.9), None, GradeOutlook("failed", None, None), id="average below 3,0: no Make-up"),
        pytest.param((5.0, 5.0, 5.0), 5.0, GradeOutlook("approved", None, None), id="approved after the Make-up"),
        pytest.param((5.0, 5.0, 5.0), 4.0, GradeOutlook("failed", None, None), id="Final average below 5,0 after the Make-up"),
        pytest.param((10.0, 10.0, 0.0), 3.0, GradeOutlook("failed", None, None), id="Make-up below 4,0 fails"),
        pytest.param((5.0,), None, GradeOutlook("make_up_exam", None, 5.0), id="1 Unit: the Make-up is its whole grade"),
        pytest.param((1.0,), None, GradeOutlook("make_up_exam", None, 5.0), id="1 Unit: no 3,0 minimum for the Make-up"),
        pytest.param((None,), None, GradeOutlook("units_in_progress", 6.0, None), id="1 Unit not posted yet"),
        pytest.param((7.0,), None, GradeOutlook("approved", None, None), id="1 Unit, direct approval"),
    ],
)
def test_grade_outlook_of_an_in_person_class(units, make_up, expected):
    assert grade_outlook(units, make_up, over_absence_limit=False, course_type="MÓDULO") == expected


@pytest.mark.parametrize("units", [(None, None, None), (9.0, 9.0, 9.0), (5.0, 5.0, 5.0)])
def test_failing_by_absences_comes_before_any_grade(units):
    assert grade_outlook(units, None, over_absence_limit=True, course_type="DISCIPLINA") == GradeOutlook(
        "failed_by_absences", None, None
    )


@pytest.mark.parametrize("course_type", ["ATIVIDADE", "BLOCO", ""])
def test_courses_outside_the_regulations_get_no_grade_outlook(course_type):
    assert grade_outlook((7.0, 5.0, None), None, over_absence_limit=False, course_type=course_type) is None
