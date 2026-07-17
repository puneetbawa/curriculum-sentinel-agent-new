from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, model_validator


class BloomLevel(str, Enum):
    remember = "Remember"
    understand = "Understand"
    apply = "Apply"
    analyse = "Analyse"
    evaluate = "Evaluate"
    create = "Create"


class EvidenceRef(BaseModel):
    source_file: str
    page: int | None = None
    section: str | None = None
    quote: str | None = None
    chunk_id: str | None = None


class Outcome(BaseModel):
    code: str
    statement: str
    bloom_level: BloomLevel | None = None
    evidence: list[EvidenceRef] = Field(default_factory=list)


class Mapping(BaseModel):
    outcome_code: str
    target_code: str
    strength: int = Field(ge=1, le=3)
    rationale: str | None = None
    evidence: list[EvidenceRef] = Field(default_factory=list)


class Assessment(BaseModel):
    name: str
    marks: float = Field(ge=0)
    outcome_codes: list[str] = Field(default_factory=list)
    assessment_type: str | None = None


class Unit(BaseModel):
    number: int
    title: str
    topics: list[str] = Field(default_factory=list)
    hours: float | None = Field(default=None, ge=0)


class Course(BaseModel):
    code: str
    title: str
    credits: float = Field(ge=0)
    lecture_hours: float = Field(default=0, ge=0)
    tutorial_hours: float = Field(default=0, ge=0)
    practical_hours: float = Field(default=0, ge=0)
    prerequisites: list[str] = Field(default_factory=list)
    course_outcomes: list[Outcome] = Field(default_factory=list)
    units: list[Unit] = Field(default_factory=list)
    assessments: list[Assessment] = Field(default_factory=list)
    mappings: list[Mapping] = Field(default_factory=list)
    category: str | None = None
    elective: bool = False
    evidence: list[EvidenceRef] = Field(default_factory=list)


class Semester(BaseModel):
    number: int = Field(ge=1, le=12)
    courses: list[Course]
    expected_credits: float | None = Field(default=None, ge=0)

    @property
    def actual_credits(self) -> float:
        return sum(course.credits for course in self.courses)


class Programme(BaseModel):
    name: str
    duration_years: int = Field(default=4, ge=1, le=10)
    total_credits: float | None = Field(default=None, ge=0)
    programme_outcomes: list[Outcome] = Field(default_factory=list)
    programme_specific_outcomes: list[Outcome] = Field(default_factory=list)


class Curriculum(BaseModel):
    programme: Programme
    semesters: list[Semester]
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_semester_order(self) -> "Curriculum":
        numbers = [semester.number for semester in self.semesters]
        if len(numbers) != len(set(numbers)):
            raise ValueError("Semester numbers must be unique.")
        return self

    @property
    def calculated_total_credits(self) -> float:
        return sum(semester.actual_credits for semester in self.semesters)
