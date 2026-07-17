# Canonical Data Model

## Programme

```json
{
  "name": "B.Tech CSE",
  "duration_years": 4,
  "total_credits": 160,
  "programme_outcomes": [],
  "programme_specific_outcomes": []
}
```

## Semester

```json
{
  "number": 3,
  "expected_credits": 20,
  "courses": []
}
```

## Course

```json
{
  "code": "CSE203",
  "title": "Data Structures",
  "credits": 4,
  "lecture_hours": 3,
  "tutorial_hours": 0,
  "practical_hours": 2,
  "prerequisites": ["CSE101"],
  "course_outcomes": [],
  "units": [],
  "assessments": [],
  "mappings": [],
  "category": "Programme Core",
  "elective": false,
  "evidence": []
}
```

## Evidence

Every extracted fact may include:

```json
{
  "source_file": "programme_booklet.pdf",
  "page": 47,
  "section": "CSE203 Course Outcomes",
  "quote": "CO1: Apply linear data structures...",
  "chunk_id": "programme_booklet.pdf-p47-c2"
}
```

## Finding

```json
{
  "rule_id": "CR-005",
  "title": "Course outcome not assessed",
  "description": "CSE203 CO4 has no linked assessment.",
  "severity": "HIGH",
  "entity_type": "course_outcome",
  "entity_id": "CSE203:CO4",
  "recommendation": "Link CO4 to a direct assessment and rubric.",
  "deterministic": true,
  "evidence": []
}
```
