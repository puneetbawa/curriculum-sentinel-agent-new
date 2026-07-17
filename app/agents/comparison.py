from pydantic import BaseModel, Field

from app.models.curriculum import Curriculum


class CourseChange(BaseModel):
    course_code: str
    change_type: str
    details: list[str] = Field(default_factory=list)


class ComparisonReport(BaseModel):
    added_courses: list[str]
    removed_courses: list[str]
    changed_courses: list[CourseChange]
    old_total_credits: float
    new_total_credits: float


def compare_curricula(old: Curriculum, new: Curriculum) -> ComparisonReport:
    old_courses = {
        course.code: course
        for semester in old.semesters
        for course in semester.courses
    }
    new_courses = {
        course.code: course
        for semester in new.semesters
        for course in semester.courses
    }

    added = sorted(new_courses.keys() - old_courses.keys())
    removed = sorted(old_courses.keys() - new_courses.keys())
    changed: list[CourseChange] = []

    for code in sorted(old_courses.keys() & new_courses.keys()):
        before = old_courses[code]
        after = new_courses[code]
        details: list[str] = []

        if before.title != after.title:
            details.append(f"Title: {before.title} → {after.title}")
        if before.credits != after.credits:
            details.append(f"Credits: {before.credits} → {after.credits}")
        if before.prerequisites != after.prerequisites:
            details.append(
                f"Prerequisites: {before.prerequisites} → {after.prerequisites}"
            )
        if [u.model_dump() for u in before.units] != [u.model_dump() for u in after.units]:
            details.append("Unit content changed")
        if [o.model_dump() for o in before.course_outcomes] != [
            o.model_dump() for o in after.course_outcomes
        ]:
            details.append("Course outcomes changed")

        if details:
            changed.append(
                CourseChange(course_code=code, change_type="modified", details=details)
            )

    return ComparisonReport(
        added_courses=added,
        removed_courses=removed,
        changed_courses=changed,
        old_total_credits=old.calculated_total_credits,
        new_total_credits=new.calculated_total_credits,
    )
