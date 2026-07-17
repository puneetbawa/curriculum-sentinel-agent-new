from app.agents.coordinator import CurriculumCoordinator
from app.models.curriculum import Curriculum


def test_detects_credit_mismatch_and_unassessed_outcome() -> None:
    curriculum = Curriculum.model_validate(
        {
            "programme": {
                "name": "Test Programme",
                "duration_years": 4,
                "total_credits": 10,
            },
            "semesters": [
                {
                    "number": 1,
                    "courses": [
                        {
                            "code": "CSE101",
                            "title": "Programming",
                            "credits": 4,
                            "course_outcomes": [
                                {
                                    "code": "CO1",
                                    "statement": "Understand programming",
                                    "bloom_level": "Understand",
                                }
                            ],
                        }
                    ],
                }
            ],
        }
    )

    report = CurriculumCoordinator().analyse(curriculum)
    rule_ids = {finding.rule_id for finding in report.findings}

    assert "CR-001" in rule_ids
    assert "CR-003" in rule_ids
    assert "CR-005" in rule_ids
