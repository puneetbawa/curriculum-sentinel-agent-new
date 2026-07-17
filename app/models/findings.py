from enum import Enum

from pydantic import BaseModel, Field

from app.models.curriculum import EvidenceRef


class Severity(str, Enum):
    info = "INFO"
    low = "LOW"
    medium = "MEDIUM"
    high = "HIGH"
    critical = "CRITICAL"


class Finding(BaseModel):
    rule_id: str
    title: str
    description: str
    severity: Severity
    entity_type: str
    entity_id: str
    recommendation: str | None = None
    evidence: list[EvidenceRef] = Field(default_factory=list)
    deterministic: bool = True


class ScoreBreakdown(BaseModel):
    programme_structure: float = 0
    sequencing_prerequisites: float = 0
    outcome_quality: float = 0
    mapping_alignment: float = 0
    assessment_alignment: float = 0
    practical_learning: float = 0
    industry_relevance: float = 0
    policy_consistency: float = 0
    accessibility: float = 0

    @property
    def total(self) -> float:
        return round(
            self.programme_structure
            + self.sequencing_prerequisites
            + self.outcome_quality
            + self.mapping_alignment
            + self.assessment_alignment
            + self.practical_learning
            + self.industry_relevance
            + self.policy_consistency
            + self.accessibility,
            2,
        )


class AnalysisReport(BaseModel):
    programme_name: str
    calculated_total_credits: float
    declared_total_credits: float | None
    decision: str
    score: float
    findings: list[Finding]
    summary: str
