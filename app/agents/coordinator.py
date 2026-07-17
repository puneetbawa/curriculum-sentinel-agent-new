from app.agents.rules import (
    AssessmentCoverageRule,
    ContentDuplicationRule,
    CourseCodeUniquenessRule,
    CreditRule,
    CurriculumRule,
    OutcomeVerbRule,
    PrerequisiteRule,
    SemesterBalanceRule,
)
from app.models.curriculum import Curriculum
from app.models.findings import AnalysisReport, Finding, Severity


class CurriculumCoordinator:
    def __init__(self, rules: list[CurriculumRule] | None = None) -> None:
        self.rules = rules or [
            CreditRule(),
            CourseCodeUniquenessRule(),
            OutcomeVerbRule(),
            PrerequisiteRule(),
            AssessmentCoverageRule(),
            SemesterBalanceRule(),
            ContentDuplicationRule(),
        ]

    def analyse(self, curriculum: Curriculum) -> AnalysisReport:
        findings: list[Finding] = []
        for rule in self.rules:
            findings.extend(rule.evaluate(curriculum))

        penalty = sum(
            {
                Severity.info: 0,
                Severity.low: 1,
                Severity.medium: 3,
                Severity.high: 7,
                Severity.critical: 12,
            }[finding.severity]
            for finding in findings
        )
        score = max(0.0, round(100 - penalty, 2))

        if any(f.severity == Severity.critical for f in findings):
            decision = "Critical Structural Issue"
        elif score < 60:
            decision = "Major Revision Required"
        elif score < 80:
            decision = "Compliant with Revisions"
        else:
            decision = "Compliant"

        summary = (
            f"{len(findings)} finding(s) were identified. "
            f"The calculated programme score is {score}/100."
        )

        return AnalysisReport(
            programme_name=curriculum.programme.name,
            calculated_total_credits=curriculum.calculated_total_credits,
            declared_total_credits=curriculum.programme.total_credits,
            decision=decision,
            score=score,
            findings=findings,
            summary=summary,
        )
