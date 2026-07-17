import re
from collections import Counter
from typing import Any

COURSE_LINE = re.compile(
    r"(?P<code>[A-Z]{2,6}[\s\-]?\d{3,4})"
    r".{0,8}(?P<title>[A-Za-z][A-Za-z0-9 &()/,\-]{3,80}?)"
    r"(?:\s+|\|)(?P<credits>\d(?:\.\d)?)\s*$",
    re.MULTILINE,
)

SEMESTER_PATTERN = re.compile(
    r"\b(?:semester|sem)\s*[-:]?\s*(I{1,3}|IV|V|VI{0,3}|[1-8])\b",
    re.IGNORECASE,
)

KEY_AREAS = {
    "Programming": ["programming", "python", "java", "c++", "problem solving"],
    "Algorithms": ["algorithm", "data structures", "daa", "complexity"],
    "Databases": ["database", "dbms", "sql", "data management"],
    "Networks": ["computer networks", "network security", "networking"],
    "Operating Systems": ["operating system", "linux", "system programming"],
    "AI and Data Science": ["artificial intelligence", "machine learning", "data science", "deep learning"],
    "Cybersecurity": ["cybersecurity", "information security", "cryptography"],
    "Software Engineering": ["software engineering", "software testing", "devops"],
    "Research and Project": ["research methodology", "project", "capstone", "dissertation"],
    "Internship": ["internship", "industrial training", "summer training"],
    "Humanities and Ethics": ["ethics", "human values", "communication", "constitution"],
    "Environment and Sustainability": ["environment", "sustainability", "green computing"],
    "Entrepreneurship": ["entrepreneurship", "innovation", "startup"],
}


def _normalise_roman(value: str) -> int | None:
    roman = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}
    value = value.upper()
    return roman.get(value, int(value) if value.isdigit() else None)


def _extract_courses(text: str) -> list[dict[str, Any]]:
    courses = []
    seen = set()
    for match in COURSE_LINE.finditer(text):
        code = re.sub(r"\s+", "", match.group("code")).upper()
        title = re.sub(r"\s+", " ", match.group("title")).strip(" |-")
        credits = float(match.group("credits"))
        key = (code, title.lower())
        if key not in seen:
            seen.add(key)
            courses.append({"Code": code, "Course Title": title, "Credits": credits})
    return courses


def _coverage(text: str) -> dict[str, bool]:
    lower = text.lower()
    return {
        area: any(keyword in lower for keyword in keywords)
        for area, keywords in KEY_AREAS.items()
    }


def analyse_curriculum(
    text: str,
    tables: list,
    programme_name: str,
    regulation: str,
    expected_semesters: int,
    expected_total_credits: float,
    selected_modules: list[str],
    additional_requirements: str,
) -> dict[str, Any]:
    courses = _extract_courses(text)
    semesters = sorted(
        {value for value in (_normalise_roman(m.group(1)) for m in SEMESTER_PATTERN.finditer(text)) if value}
    )
    coverage = _coverage(text)
    detected_credits = round(sum(c["Credits"] for c in courses), 2)

    findings = []
    gaps = []
    recommendations = []
    points = 0
    max_points = 0

    def add_finding(category, status, observation, action):
        findings.append({
            "Category": category,
            "Status": status,
            "Observation": observation,
            "Recommended Action": action,
        })

    max_points += 20
    if len(semesters) >= expected_semesters:
        points += 20
        add_finding("Semester structure", "Compliant", f"{len(semesters)} semesters detected.", "No action required.")
    else:
        add_finding("Semester structure", "Review", f"Only {len(semesters)} semester headings detected.", "Check missing or inconsistent semester headings.")
        gaps.append("The booklet does not clearly expose all expected semester headings.")

    max_points += 20
    if courses:
        points += 20
        add_finding("Course inventory", "Detected", f"{len(courses)} structured course entries detected.", "Verify course codes and titles against the approved scheme.")
    else:
        add_finding("Course inventory", "Review", "No consistently formatted course rows were detected.", "Use tables containing course code, title and credits.")
        gaps.append("The course scheme may not use a machine-readable and consistent format.")

    max_points += 20
    credit_difference = abs(detected_credits - expected_total_credits)
    if courses and credit_difference <= max(4, expected_total_credits * 0.05):
        points += 20
        add_finding("Credit total", "Within tolerance", f"{detected_credits} credits detected against {expected_total_credits} expected.", "Confirm elective and non-credit course treatment.")
    else:
        add_finding("Credit total", "Review", f"{detected_credits} credits detected against {expected_total_credits} expected.", "Reconcile semester-wise and category-wise credit totals.")
        gaps.append("Detected credits do not sufficiently match the expected programme total.")

    max_points += 40
    covered_count = sum(coverage.values())
    points += round(40 * covered_count / len(coverage))
    missing_areas = [area for area, present in coverage.items() if not present]
    add_finding(
        "Knowledge-area coverage",
        "Broad coverage" if covered_count >= 10 else "Review",
        f"{covered_count} of {len(coverage)} reference areas were identified.",
        "Review missing areas: " + (", ".join(missing_areas) if missing_areas else "None"),
    )

    for area in missing_areas:
        gaps.append(f"No clear evidence was detected for the curriculum area: {area}.")

    title_words = [
        word.lower()
        for course in courses
        for word in re.findall(r"[A-Za-z]{4,}", course["Course Title"])
        if word.lower() not in {"course", "laboratory", "engineering", "introduction"}
    ]
    repeated = [word for word, count in Counter(title_words).most_common(10) if count >= 3]
    if repeated:
        recommendations.append(
            "Review possible content overlap across courses associated with frequently repeated themes: "
            + ", ".join(repeated) + "."
        )

    recommendations.extend([
        "Publish a semester-wise scheme containing course code, title, category, L-T-P structure and credits.",
        "Provide explicit mapping among Programme Educational Objectives, Programme Outcomes, Programme-Specific Outcomes and Course Outcomes.",
        "Document prerequisite chains and vertical progression from foundational to advanced courses.",
        "Maintain a curriculum compliance matrix covering regulatory requirements, employability, multidisciplinary learning and emerging technologies.",
        "Use an annual curriculum review process supported by stakeholder feedback, attainment data and benchmark comparisons.",
    ])

    if additional_requirements.strip():
        recommendations.append(
            "Address the additional verification requirement explicitly in the final curriculum review: "
            + additional_requirements.strip()
        )

    score = int(round(100 * points / max_points)) if max_points else 0
    executive_summary = (
        f"The uploaded booklet for {programme_name} ({regulation}) was analysed as the primary source. "
        f"The system detected {len(courses)} structured course entries, {len(semesters)} semester headings "
        f"and {detected_credits} credits. The rule-based compliance score is {score}%. "
        "Items marked for review should be validated manually against the formally approved curriculum."
    )

    return {
        "programme_name": programme_name,
        "regulation": regulation,
        "selected_modules": selected_modules,
        "executive_summary": executive_summary,
        "summary": {
            "course_count": len(courses),
            "semester_count": len(semesters),
            "detected_total_credits": detected_credits,
            "expected_total_credits": expected_total_credits,
            "compliance_score": score,
        },
        "findings": findings,
        "courses": courses,
        "coverage": coverage,
        "gaps": gaps or ["No major rule-based gaps were detected; expert review is still required."],
        "recommendations": recommendations,
        "ai_recommendations": "",
    }
