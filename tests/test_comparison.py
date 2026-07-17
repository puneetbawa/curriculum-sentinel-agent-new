from app.agents.comparison import compare_curricula
from app.models.curriculum import Curriculum


def test_comparison_detects_credit_change() -> None:
    old = Curriculum.model_validate(
        {
            "programme": {"name": "P", "total_credits": 4},
            "semesters": [
                {
                    "number": 1,
                    "courses": [{"code": "C1", "title": "Course", "credits": 4}],
                }
            ],
        }
    )
    new = Curriculum.model_validate(
        {
            "programme": {"name": "P", "total_credits": 5},
            "semesters": [
                {
                    "number": 1,
                    "courses": [{"code": "C1", "title": "Course", "credits": 5}],
                }
            ],
        }
    )

    report = compare_curricula(old, new)
    assert report.changed_courses[0].course_code == "C1"
    assert "Credits: 4.0 → 5.0" in report.changed_courses[0].details
