import os
import pandas as pd
import streamlit as st

from src.document_parser import extract_document
from src.curriculum_analyzer import analyse_curriculum
from src.llm_service import enhance_with_openai
from src.report_generator import create_docx_report, create_pdf_report
from src.utils import safe_filename

st.set_page_config(
    page_title="Curriculum Verification Agent",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Curriculum Verification Agent")
st.caption(
    "Analyse, verify, compare and improve a complete four-year curriculum "
    "using the programme booklet as the primary source of truth."
)

with st.sidebar:
    st.header("Configuration")
    programme_name = st.text_input("Programme name", "B.Tech. Computer Science and Engineering")
    regulation = st.text_input("Regulation / academic year", "2026–27")
    expected_semesters = st.number_input("Expected semesters", 1, 12, 8)
    expected_total_credits = st.number_input("Expected total credits", 1, 300, 160)
    use_ai = st.checkbox("Use OpenAI for enhanced recommendations", value=False)
    st.info("For AI enhancement, add OPENAI_API_KEY in Render Environment Variables.")

uploaded_file = st.file_uploader(
    "Upload the programme booklet",
    type=["pdf", "docx", "txt", "csv"],
    help="PDF, DOCX, TXT and CSV files are supported.",
)

analysis_mode = st.multiselect(
    "Select analysis modules",
    [
        "Document completeness",
        "Semester and course structure",
        "Credit distribution",
        "Course outcome coverage",
        "Curriculum gaps",
        "Duplication and progression",
        "NEP-style multidisciplinary indicators",
        "Improvement recommendations",
    ],
    default=[
        "Document completeness",
        "Semester and course structure",
        "Credit distribution",
        "Curriculum gaps",
        "Improvement recommendations",
    ],
)

additional_requirements = st.text_area(
    "Additional verification requirements",
    placeholder="Example: Verify AI/ML progression, laboratory coverage, internship and project credits.",
)

if uploaded_file and st.button("Analyse Curriculum", type="primary", use_container_width=True):
    try:
        with st.spinner("Reading and analysing the programme booklet..."):
            parsed = extract_document(uploaded_file)
            result = analyse_curriculum(
                text=parsed["text"],
                tables=parsed["tables"],
                programme_name=programme_name,
                regulation=regulation,
                expected_semesters=int(expected_semesters),
                expected_total_credits=float(expected_total_credits),
                selected_modules=analysis_mode,
                additional_requirements=additional_requirements,
            )

            if use_ai:
                result["ai_recommendations"] = enhance_with_openai(
                    result=result,
                    document_excerpt=parsed["text"][:12000],
                    additional_requirements=additional_requirements,
                )

        st.success("Analysis completed.")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Detected courses", result["summary"]["course_count"])
        c2.metric("Detected semesters", result["summary"]["semester_count"])
        c3.metric("Detected credits", result["summary"]["detected_total_credits"])
        c4.metric("Compliance score", f'{result["summary"]["compliance_score"]}%')

        st.subheader("Executive Summary")
        st.write(result["executive_summary"])

        st.subheader("Verification Findings")
        findings_df = pd.DataFrame(result["findings"])
        st.dataframe(findings_df, use_container_width=True, hide_index=True)

        if result["courses"]:
            st.subheader("Detected Course Inventory")
            st.dataframe(pd.DataFrame(result["courses"]), use_container_width=True, hide_index=True)

        st.subheader("Curriculum Gaps")
        for gap in result["gaps"]:
            st.warning(gap)

        st.subheader("Recommendations")
        for idx, recommendation in enumerate(result["recommendations"], 1):
            st.write(f"**{idx}.** {recommendation}")

        if result.get("ai_recommendations"):
            st.subheader("AI-Enhanced Recommendations")
            st.write(result["ai_recommendations"])

        st.subheader("Download Reports")
        base_name = safe_filename(programme_name) or "curriculum_report"
        docx_data = create_docx_report(result)
        pdf_data = create_pdf_report(result)

        d1, d2 = st.columns(2)
        d1.download_button(
            "Download Word Report",
            data=docx_data,
            file_name=f"{base_name}_analysis.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            use_container_width=True,
        )
        d2.download_button(
            "Download PDF Report",
            data=pdf_data,
            file_name=f"{base_name}_analysis.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

        with st.expander("Extracted document preview"):
            st.text(parsed["text"][:15000])

    except Exception as exc:
        st.error(f"Analysis failed: {exc}")
        st.exception(exc)

elif not uploaded_file:
    st.info("Upload a programme booklet to begin.")
