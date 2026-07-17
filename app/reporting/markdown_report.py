from app.models.findings import AnalysisReport


def to_markdown(report: AnalysisReport) -> str:
    lines = [
        f"# Curriculum Audit: {report.programme_name}",
        "",
        f"**Decision:** {report.decision}",
        f"**Score:** {report.score}/100",
        f"**Declared credits:** {report.declared_total_credits}",
        f"**Calculated credits:** {report.calculated_total_credits}",
        "",
        "## Executive Summary",
        "",
        report.summary,
        "",
        "## Findings",
        "",
    ]

    if not report.findings:
        lines.append("No rule violations were identified.")
        return "\n".join(lines)

    for index, finding in enumerate(report.findings, start=1):
        lines.extend(
            [
                f"### {index}. {finding.title}",
                "",
                f"- **Rule:** `{finding.rule_id}`",
                f"- **Severity:** {finding.severity.value}",
                f"- **Entity:** {finding.entity_type} — `{finding.entity_id}`",
                f"- **Finding:** {finding.description}",
                f"- **Recommendation:** {finding.recommendation or 'Human review required.'}",
                "",
            ]
        )

    return "\n".join(lines)
