from io import BytesIO

from docx import Document
from docx.shared import Inches
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak


def create_docx_report(result: dict) -> bytes:
    doc = Document()
    doc.add_heading("Curriculum Verification Report", 0)
    doc.add_paragraph(f"Programme: {result['programme_name']}")
    doc.add_paragraph(f"Regulation / Academic Year: {result['regulation']}")

    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(result["executive_summary"])

    doc.add_heading("Summary Indicators", level=1)
    for key, value in result["summary"].items():
        doc.add_paragraph(f"{key.replace('_', ' ').title()}: {value}")

    doc.add_heading("Verification Findings", level=1)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    headers = ["Category", "Status", "Observation", "Recommended Action"]
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
    for item in result["findings"]:
        cells = table.add_row().cells
        for i, header in enumerate(headers):
            cells[i].text = str(item[header])

    doc.add_heading("Curriculum Gaps", level=1)
    for item in result["gaps"]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("Recommendations", level=1)
    for item in result["recommendations"]:
        doc.add_paragraph(item, style="List Number")

    if result.get("ai_recommendations"):
        doc.add_heading("AI-Enhanced Recommendations", level=1)
        doc.add_paragraph(result["ai_recommendations"])

    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def create_pdf_report(result: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
    )
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Curriculum Verification Report", styles["Title"]),
        Spacer(1, 8),
        Paragraph(f"<b>Programme:</b> {result['programme_name']}", styles["BodyText"]),
        Paragraph(f"<b>Regulation / Academic Year:</b> {result['regulation']}", styles["BodyText"]),
        Spacer(1, 10),
        Paragraph("Executive Summary", styles["Heading1"]),
        Paragraph(result["executive_summary"], styles["BodyText"]),
        Spacer(1, 10),
        Paragraph("Verification Findings", styles["Heading1"]),
    ]

    data = [["Category", "Status", "Observation"]]
    for item in result["findings"]:
        data.append([
            Paragraph(item["Category"], styles["BodyText"]),
            Paragraph(item["Status"], styles["BodyText"]),
            Paragraph(item["Observation"], styles["BodyText"]),
        ])
    table = Table(data, colWidths=[40 * mm, 30 * mm, 90 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(table)

    story.extend([Spacer(1, 10), Paragraph("Curriculum Gaps", styles["Heading1"])])
    for item in result["gaps"]:
        story.append(Paragraph(f"• {item}", styles["BodyText"]))

    story.extend([Spacer(1, 10), Paragraph("Recommendations", styles["Heading1"])])
    for index, item in enumerate(result["recommendations"], 1):
        story.append(Paragraph(f"{index}. {item}", styles["BodyText"]))

    if result.get("ai_recommendations"):
        story.extend([
            PageBreak(),
            Paragraph("AI-Enhanced Recommendations", styles["Heading1"]),
            Paragraph(result["ai_recommendations"].replace("\n", "<br/>"), styles["BodyText"]),
        ])

    doc.build(story)
    return buffer.getvalue()
