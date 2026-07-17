# Programme Booklet Extraction Guide

## Preferred booklet characteristics

- Searchable PDF rather than scanned images
- Consistent course-code format
- Clear semester tables
- Separate sections for COs, units, assessment, POs, and PSOs
- Page numbers
- Version and approval date
- Explicit elective baskets and prerequisite rules

## Extraction stages

### Stage 1 — Document registration

Capture:

- filename;
- SHA-256 checksum;
- programme;
- regulation/version;
- approval date;
- academic year;
- source owner.

### Stage 2 — Structural segmentation

Identify:

- programme overview;
- semester scheme;
- course descriptions;
- policies;
- electives;
- internship;
- capstone;
- outcome mappings.

### Stage 3 — Course extraction

For each course extract:

- code;
- title;
- credits;
- L-T-P;
- semester;
- category;
- prerequisites;
- objectives;
- COs;
- units and hours;
- assessments;
- mappings;
- references.

### Stage 4 — Validation

Check:

- all course codes in semester tables have course descriptions;
- total credits reconcile;
- CO codes are unique within a course;
- mapping targets exist;
- prerequisite codes exist;
- unit hours and contact hours are plausible.

### Stage 5 — Human confirmation

Present uncertain fields in a correction table before final analysis.

## Scanned booklet support

Add OCR only when necessary. A production implementation should store page images, OCR confidence, and bounding boxes so a reviewer can inspect the original region.
