from src.curriculum_analyzer import analyse_curriculum


def test_basic_analysis():
    text = """
    Semester I
    CSE101 Programming Fundamentals 4
    Semester II
    CSE102 Data Structures 4
    """
    result = analyse_curriculum(
        text=text,
        tables=[],
        programme_name="Test Programme",
        regulation="2026",
        expected_semesters=2,
        expected_total_credits=8,
        selected_modules=[],
        additional_requirements="",
    )
    assert result["summary"]["course_count"] == 2
    assert result["summary"]["semester_count"] == 2
