from abc import ABC, abstractmethod
from collections import Counter
import re

import networkx as nx
from rapidfuzz.fuzz import token_set_ratio

from app.models.curriculum import Curriculum
from app.models.findings import Finding, Severity


MEASURABLE_VERBS = {
    "apply", "analyse", "analyze", "assess", "build", "calculate", "classify",
    "compare", "create", "demonstrate", "design", "develop", "differentiate",
    "evaluate", "examine", "explain", "formulate", "implement", "interpret",
    "investigate", "justify", "model", "optimize", "predict", "propose",
    "solve", "test", "validate", "verify",
}
VAGUE_VERBS = {"understand", "know", "learn", "appreciate", "familiarize", "be aware"}


class CurriculumRule(ABC):
    rule_id: str

    @abstractmethod
    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        raise NotImplementedError


class CreditRule(CurriculumRule):
    rule_id = "CR-001"

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        declared = curriculum.programme.total_credits
        calculated = curriculum.calculated_total_credits
        if declared is None or abs(declared - calculated) < 0.01:
            return []
        return [
            Finding(
                rule_id=self.rule_id,
                title="Programme credit mismatch",
                description=f"Declared credits are {declared}, while course credits total {calculated}.",
                severity=Severity.high,
                entity_type="programme",
                entity_id=curriculum.programme.name,
                recommendation="Reconcile the programme summary and semester-wise course tables.",
            )
        ]


class CourseCodeUniquenessRule(CurriculumRule):
    rule_id = "CR-002"

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        codes = [
            course.code
            for semester in curriculum.semesters
            for course in semester.courses
        ]
        duplicates = [code for code, count in Counter(codes).items() if count > 1]
        return [
            Finding(
                rule_id=self.rule_id,
                title="Duplicate course code",
                description=f"Course code {code} occurs more than once.",
                severity=Severity.high,
                entity_type="course",
                entity_id=code,
                recommendation="Use unique course codes or explicitly mark equivalent/repeated offerings.",
            )
            for code in duplicates
        ]


class OutcomeVerbRule(CurriculumRule):
    rule_id = "CR-003"

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        findings: list[Finding] = []
        for semester in curriculum.semesters:
            for course in semester.courses:
                for outcome in course.course_outcomes:
                    text = outcome.statement.lower().strip()
                    first_words = " ".join(re.findall(r"[a-z]+", text)[:2])
                    measurable = any(text.startswith(verb) for verb in MEASURABLE_VERBS)
                    vague = any(text.startswith(verb) for verb in VAGUE_VERBS) or first_words in VAGUE_VERBS
                    if vague or not measurable:
                        findings.append(
                            Finding(
                                rule_id=self.rule_id,
                                title="Course outcome may not be measurable",
                                description=f"{course.code} {outcome.code}: “{outcome.statement}”",
                                severity=Severity.medium,
                                entity_type="course_outcome",
                                entity_id=f"{course.code}:{outcome.code}",
                                recommendation="Begin with an observable action verb and specify the expected performance.",
                                evidence=outcome.evidence,
                            )
                        )
        return findings


class PrerequisiteRule(CurriculumRule):
    rule_id = "CR-004"

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        findings: list[Finding] = []
        semester_by_code = {
            course.code: semester.number
            for semester in curriculum.semesters
            for course in semester.courses
        }
        graph = nx.DiGraph()

        for semester in curriculum.semesters:
            for course in semester.courses:
                graph.add_node(course.code)
                for prerequisite in course.prerequisites:
                    graph.add_edge(prerequisite, course.code)
                    if prerequisite not in semester_by_code:
                        findings.append(
                            Finding(
                                rule_id=self.rule_id,
                                title="Missing prerequisite course",
                                description=f"{course.code} references {prerequisite}, which is not present.",
                                severity=Severity.high,
                                entity_type="course",
                                entity_id=course.code,
                                recommendation="Add the prerequisite course, correct its code, or document an external prerequisite.",
                            )
                        )
                    elif semester_by_code[prerequisite] >= semester.number:
                        findings.append(
                            Finding(
                                rule_id=self.rule_id,
                                title="Invalid prerequisite sequencing",
                                description=(
                                    f"{prerequisite} is scheduled in semester "
                                    f"{semester_by_code[prerequisite]}, not before {course.code}."
                                ),
                                severity=Severity.critical,
                                entity_type="course",
                                entity_id=course.code,
                                recommendation="Move the prerequisite earlier or revise the dependency.",
                            )
                        )

        try:
            cycle = nx.find_cycle(graph)
            if cycle:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        title="Circular prerequisite chain",
                        description=f"Detected cycle: {cycle}",
                        severity=Severity.critical,
                        entity_type="programme",
                        entity_id=curriculum.programme.name,
                        recommendation="Break the circular dependency and re-sequence the courses.",
                    )
                )
        except nx.NetworkXNoCycle:
            pass

        return findings


class AssessmentCoverageRule(CurriculumRule):
    rule_id = "CR-005"

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        findings: list[Finding] = []
        for semester in curriculum.semesters:
            for course in semester.courses:
                assessed = {
                    code
                    for assessment in course.assessments
                    for code in assessment.outcome_codes
                }
                for outcome in course.course_outcomes:
                    if outcome.code not in assessed:
                        findings.append(
                            Finding(
                                rule_id=self.rule_id,
                                title="Course outcome not assessed",
                                description=f"{course.code} {outcome.code} has no linked assessment.",
                                severity=Severity.high,
                                entity_type="course_outcome",
                                entity_id=f"{course.code}:{outcome.code}",
                                recommendation="Link the outcome to a valid direct assessment and rubric.",
                                evidence=outcome.evidence,
                            )
                        )
        return findings


class SemesterBalanceRule(CurriculumRule):
    rule_id = "CR-006"

    def __init__(self, tolerance: float = 4.0) -> None:
        self.tolerance = tolerance

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        credits = [semester.actual_credits for semester in curriculum.semesters]
        if len(credits) < 2:
            return []
        average = sum(credits) / len(credits)
        findings = []
        for semester in curriculum.semesters:
            deviation = semester.actual_credits - average
            if abs(deviation) > self.tolerance:
                findings.append(
                    Finding(
                        rule_id=self.rule_id,
                        title="Uneven semester credit load",
                        description=(
                            f"Semester {semester.number} has {semester.actual_credits} credits; "
                            f"programme average is {average:.1f}."
                        ),
                        severity=Severity.medium,
                        entity_type="semester",
                        entity_id=str(semester.number),
                        recommendation="Review sequencing and distribute workload more evenly.",
                    )
                )
        return findings


class ContentDuplicationRule(CurriculumRule):
    rule_id = "CR-007"

    def __init__(self, similarity_threshold: int = 88) -> None:
        self.similarity_threshold = similarity_threshold

    def evaluate(self, curriculum: Curriculum) -> list[Finding]:
        courses = [
            course
            for semester in curriculum.semesters
            for course in semester.courses
        ]
        findings: list[Finding] = []
        for index, left in enumerate(courses):
            left_text = " ".join(
                topic for unit in left.units for topic in unit.topics
            )
            if not left_text:
                continue
            for right in courses[index + 1:]:
                right_text = " ".join(
                    topic for unit in right.units for topic in unit.topics
                )
                if not right_text:
                    continue
                similarity = token_set_ratio(left_text, right_text)
                if similarity >= self.similarity_threshold:
                    findings.append(
                        Finding(
                            rule_id=self.rule_id,
                            title="Potential content duplication",
                            description=(
                                f"{left.code} and {right.code} have {similarity}% topic similarity."
                            ),
                            severity=Severity.medium,
                            entity_type="course_pair",
                            entity_id=f"{left.code}|{right.code}",
                            recommendation="Confirm intentional scaffolding or remove unnecessary duplication.",
                        )
                    )
        return findings
