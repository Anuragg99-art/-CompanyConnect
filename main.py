
import streamlit as st
import os
import glob
import json
import pandas as pd

from io import BytesIO
from datetime import datetime
from xml.sax.saxutils import escape

from document_processor import process_company_documents

from database import (
    initialize_database,
    save_company_profile,
    get_companies,
    get_financial_records
)

from compatibility_engine import run_compatibility_analysis

from opportunity_engine import generate_opportunity_report

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from reportlab.lib.styles import getSampleStyleSheet

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


# ==========================================
# 1. INITIALIZATION
# ==========================================

st.set_page_config(
    page_title="CompanyConnect",
    page_icon="🏢",
    layout="wide"
)

initialize_database()

st.title("🏢 CompanyConnect")

st.caption(
    "Intelligent Business Partnership & Compatibility Analysis"
)

st.divider()


# ==========================================
# 2. VALIDATION STORAGE
# ==========================================

VALIDATION_FILE = "validation_labels.json"


def load_validation_labels():

    if not os.path.exists(VALIDATION_FILE):
        return {}

    try:

        with open(
            VALIDATION_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

            return data if isinstance(data, dict) else {}

    except (json.JSONDecodeError, OSError):

        return {}


def save_validation_labels(labels):

    with open(
        VALIDATION_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            labels,
            file,
            indent=4,
            ensure_ascii=False
        )


def get_pair_key(result):

    return (
        result["company_a"]
        + "|||"
        + result["company_b"]
    )


# ==========================================
# 3. PDF REPORT GENERATOR
# ==========================================

def safe_text(value):

    if value is None:
        return "Not available"

    return escape(str(value))


def create_pdf_report(result, report):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    story = []

    # Title

    story.append(
        Paragraph(
            "CompanyConnect Partnership Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 15))

    title = (
        f"{result['company_a']} + {result['company_b']}"
    )

    story.append(
        Paragraph(
            safe_text(title),
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 15))

    # =====================================
    # COMPATIBILITY SUMMARY
    # =====================================

    score_data = [

        ["Parameter", "Result"],

        [
            "Overall Compatibility",
            result["overall_score"]
        ],

        [
            "Business Compatibility",
            result["business_compatibility_score"]
        ],

        [
            "Financial Health",
            result["financial_health_score"]
        ],

        [
            "Strategic Compatibility",
            result["strategic_compatibility_score"]
        ],

        [
            "Primary Relationship",
            report["primary_relationship"]
        ],

        [
            "Best Supported Direction",
            report["primary_direction_label"]
        ],

        [
            "Reciprocity Score",
            result["reciprocity_score"]
        ]

    ]

    table = Table(
        [
            [
                safe_text(row[0]),
                safe_text(row[1])
            ]
            for row in score_data
        ],
        colWidths=[190, 280]
    )

    table.setStyle(
        TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.darkblue
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                8
            )

        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    # =====================================
    # BUSINESS OPPORTUNITY ANALYSIS
    # =====================================

    story.append(
        Paragraph(
            "Business Opportunity Analysis",
            styles["Heading2"]
        )
    )

    story.append(
        Paragraph(
            safe_text(report["overall_summary"]),
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 15))

    # =====================================
    # PRIMARY OPPORTUNITIES
    # =====================================

    for direction in report["directions"]:

        heading = (
            f"{direction['provider']} → "
            f"{direction['recipient']}"
        )

        story.append(
            Paragraph(
                safe_text(heading),
                styles["Heading3"]
            )
        )

        story.append(
            Paragraph(
                "<b>Relationship Type:</b> "
                + safe_text(direction["relationship_type"]),
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                "<b>Evidence Level:</b> "
                + safe_text(direction["evidence_level"]),
                styles["BodyText"]
            )
        )

        story.append(
            Paragraph(
                safe_text(direction["classification_reason"]),
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 8))

        story.append(
            Paragraph(
                "<b>Provider Evidence:</b>",
                styles["BodyText"]
            )
        )

        for item in direction["provider_classification_evidence"]:

            story.append(
                Paragraph(
                    "- " + safe_text(item),
                    styles["BodyText"]
                )
            )

        story.append(
            Paragraph(
                "<b>Recipient Evidence:</b>",
                styles["BodyText"]
            )
        )

        for item in direction["recipient_classification_evidence"]:

            story.append(
                Paragraph(
                    "- " + safe_text(item),
                    styles["BodyText"]
                )
            )

        # Semantic evidence

        if direction["semantic_matches"]:

            story.append(Spacer(1, 8))

            story.append(
                Paragraph(
                    "<b>Semantic Matching Evidence:</b>",
                    styles["BodyText"]
                )
            )

            for match in direction["semantic_matches"]:

                story.append(
                    Paragraph(
                        "<b>Requirement:</b> "
                        + safe_text(match["requirement"]),
                        styles["BodyText"]
                    )
                )

                story.append(
                    Paragraph(
                        "<b>Matching Offering:</b> "
                        + safe_text(match["offering"]),
                        styles["BodyText"]
                    )
                )

                story.append(
                    Paragraph(
                        "<b>Cosine Similarity:</b> "
                        + safe_text(match["similarity"]),
                        styles["BodyText"]
                    )
                )

                story.append(Spacer(1, 5))

        story.append(Spacer(1, 15))

    # =====================================
    # SECONDARY OPPORTUNITIES
    # =====================================

    if report["secondary_overlaps"]:

        story.append(
            Paragraph(
                "Other Possible Relationships",
                styles["Heading2"]
            )
        )

        for direction in report["secondary_overlaps"]:

            heading = (
                f"{direction['provider']} → "
                f"{direction['recipient']}"
            )

            story.append(
                Paragraph(
                    safe_text(heading),
                    styles["Heading3"]
                )
            )

            story.append(
                Paragraph(
                    "<b>Possible Relationship:</b> "
                    + safe_text(direction["relationship_type"]),
                    styles["BodyText"]
                )
            )

            story.append(
                Paragraph(
                    "<b>Evidence Level:</b> "
                    + safe_text(direction["evidence_level"]),
                    styles["BodyText"]
                )
            )

            story.append(
                Paragraph(
                    safe_text(direction["classification_reason"]),
                    styles["BodyText"]
                )
            )

            if direction["direction_score"] is not None:

                story.append(
                    Paragraph(
                        "<b>Directional Score:</b> "
                        + safe_text(direction["direction_score"]),
                        styles["BodyText"]
                    )
                )

            story.append(Spacer(1, 12))

    # =====================================
    # DUE DILIGENCE
    # =====================================

    story.append(
        Paragraph(
            "Recommended Due Diligence",
            styles["Heading2"]
        )
    )

    due_diligence = [

        "Verify product specifications and technical compatibility.",

        "Check manufacturing and supply capacity.",

        "Evaluate pricing and commercial terms.",

        "Verify financial stability and payment conditions.",

        "Review geographical and logistical feasibility.",

        "Review legal and regulatory requirements."

    ]

    for item in due_diligence:

        story.append(
            Paragraph(
                "- " + safe_text(item),
                styles["BodyText"]
            )
        )

    story.append(Spacer(1, 15))

    story.append(
        Paragraph(
            "Disclaimer: Compatibility scores and relationship "
            "classifications are preliminary algorithmic screening "
            "indicators. They do not establish commercial feasibility "
            "or guarantee successful partnerships. Independent "
            "verification and due diligence are necessary.",
            styles["Italic"]
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "Generated: "
            + datetime.now().strftime("%d-%m-%Y"),
            styles["BodyText"]
        )
    )

    doc.build(story)

    return buffer.getvalue()


# ==========================================
# 4. DASHBOARD TABS
# ==========================================

(
    overview_tab,
    company_tab,
    financial_tab,
    partnership_tab,
    validation_tab,
    data_tab
) = st.tabs(

    [
        "Overview",
        "Companies",
        "Financial Overview",
        "Partnership Explorer",
        "Validation Dashboard",
        "Data Management"
    ]

)


# ==========================================
# 5. DATA MANAGEMENT
# ==========================================

with data_tab:

    st.header("Document Management")

    st.write(
        "Process company description PDFs and financial Excel workbooks."
    )

    st.info(
        "Expected filenames: CompanyName_description.pdf "
        "and CompanyName_financials.xlsx"
    )

    if st.button("Process All Company Documents"):

        pdf_files = glob.glob(
            "uploads/*_description.pdf"
        )

        os.makedirs(
            "extracted_data",
            exist_ok=True
        )

        successful = 0

        if not pdf_files:

            st.warning("No company PDF files found.")

        else:

            for pdf_path in pdf_files:

                prefix = os.path.basename(
                    pdf_path
                ).replace(
                    "_description.pdf",
                    ""
                )

                excel_path = os.path.join(
                    "uploads",
                    f"{prefix}_financials.xlsx"
                )

                if not os.path.exists(excel_path):

                    st.warning(
                        f"Financial file missing: {prefix}"
                    )

                    continue

                try:

                    profile = process_company_documents(
                        pdf_path,
                        excel_path
                    )

                    output_path = os.path.join(
                        "extracted_data",
                        f"{prefix}_profile.json"
                    )

                    with open(
                        output_path,
                        "w",
                        encoding="utf-8"
                    ) as file:

                        json.dump(
                            profile,
                            file,
                            indent=4,
                            ensure_ascii=False
                        )

                    successful += 1

                    st.success(
                        f"Processed: {profile['company_name']}"
                    )

                except Exception as error:

                    st.error(
                        f"Error processing {prefix}: {error}"
                    )

            st.info(
                f"Successfully processed {successful} companies."
            )

    st.divider()

    st.subheader("SQL Database")

    if st.button("Save All Profiles to Database"):

        profile_files = glob.glob(
            "extracted_data/*_profile.json"
        )

        successful = 0

        for path in profile_files:

            try:

                with open(
                    path,
                    "r",
                    encoding="utf-8"
                ) as file:

                    profile = json.load(file)

                save_company_profile(profile)

                successful += 1

            except Exception as error:

                st.error(
                    f"Database error: {error}"
                )

        st.session_state.pop(
            "compatibility_results",
            None
        )

        st.success(
            f"Saved {successful} company profiles to database."
        )


# ==========================================
# 6. RETRIEVE DATABASE INFORMATION
# ==========================================

companies = get_companies()

financial_records = get_financial_records()

company_count = len(companies)

pair_count = (
    company_count * (company_count - 1) // 2
)

company_lookup = {

    company["company_name"]: company

    for company in companies

}


# ==========================================
# 7. GET SAVED ANALYSIS RESULTS
# ==========================================

results = st.session_state.get(
    "compatibility_results",
    []
)

reports_by_pair = {}

if results:

    for result in results:

        company_a = company_lookup.get(
            result["company_a"]
        )

        company_b = company_lookup.get(
            result["company_b"]
        )

        if company_a is None or company_b is None:
            continue

        pair_key = get_pair_key(result) if "get_pair_key" in globals() else (
            result["company_a"] + "|||" + result["company_b"]
        )

        try:

            reports_by_pair[pair_key] = generate_opportunity_report(
                company_a,
                company_b,
                result
            )

        except Exception:
            continue


# ==========================================
# 8. OVERVIEW DASHBOARD
# ==========================================

with overview_tab:

    st.header("CompanyConnect Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Companies Registered",
        company_count
    )

    col2.metric(
        "Possible Partnerships",
        pair_count
    )

    valid_scores = [

        result["overall_score"]

        for result in results

        if result["overall_score"] is not None

    ]

    best_score = (
        max(valid_scores)
        if valid_scores
        else None
    )

    col3.metric(
        "Highest Compatibility",
        f"{best_score}/100"
        if best_score is not None
        else "Not analysed"
    )

    st.divider()

    st.subheader("Registered Companies")

    if companies:

        overview_data = []

        for company in companies:

            overview_data.append({

                "Company": company["company_name"],

                "Industry": company.get("industry"),

                "Location": company.get("location"),

                "Years Profitable": company.get("years_profitable")

            })

        st.dataframe(
            pd.DataFrame(overview_data),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No company profiles available.")

    st.divider()

    st.subheader("Top Potential Partnerships")

    if results:

        for result in results[:5]:

            if result["overall_score"] is not None:

                st.write(
                    f"**{result['company_a']} + "
                    f"{result['company_b']}** "
                    f"— {result['overall_score']}/100"
                )

    else:

        st.info(
            "Run Compatibility Analysis in Partnership Explorer."
        )


# ==========================================
# 9. COMPANY PROFILES
# ==========================================

with company_tab:

    st.header("Company Profiles")

    if companies:

        selected_company = st.selectbox(

            "Select a company",

            [
                company["company_name"]
                for company in companies
            ]

        )

        company = company_lookup[selected_company]

        st.subheader(selected_company)

        col1, col2 = st.columns(2)

        with col1:

            st.write("**Industry**")

            st.write(
                company.get("industry") or "Not available"
            )

            st.write("**Location**")

            st.write(
                company.get("location") or "Not available"
            )

            st.write("**Years Operating**")

            st.write(
                company.get("years_operating")
                if company.get("years_operating") is not None
                else "Not available"
            )

        with col2:

            st.write("**Years Profitable**")

            st.write(
                company.get("years_profitable")
                if company.get("years_profitable") is not None
                else "Not available"
            )

            st.write("**Products and Services**")

            st.write(
                company.get("products") or "Not available"
            )

            st.write("**Requirements**")

            st.write(
                company.get("requirements") or "Not available"
            )

        st.divider()

        st.subheader("Capabilities")

        st.write(
            company.get("capabilities") or "Not available"
        )

        st.subheader("Business Objectives")

        st.write(
            company.get("objectives") or "Not available"
        )

    else:

        st.info("No company profiles available.")


# ==========================================
# 10. FINANCIAL OVERVIEW
# ==========================================

with financial_tab:

    st.header("Financial Overview")

    if financial_records:

        financial_df = pd.DataFrame(financial_records)

        selected_company = st.selectbox(

            "Select company",

            sorted(
                financial_df["company_name"].unique()
            ),

            key="financial_company"

        )

        filtered_df = financial_df[

            financial_df["company_name"] == selected_company

        ]

        st.subheader("Historical Financial Records")

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        sheet_options = (

            filtered_df["sheet_name"]

            .dropna()

            .unique()

        )

        if len(sheet_options) > 0:

            selected_sheet = st.selectbox(

                "Select Financial Statement",

                sheet_options,

                key="financial_sheet"

            )

            chart_df = filtered_df[

                filtered_df["sheet_name"] == selected_sheet

            ].copy()

            chart_df = chart_df.sort_values(
                "financial_year"
            )

            chart_columns = [

                column

                for column in ["revenue", "net_profit"]

                if column in chart_df.columns

                and chart_df[column].notna().any()

            ]

            if chart_columns:

                st.subheader("Revenue and Profit Trends")

                chart_data = chart_df.set_index(
                    "financial_year"
                )[chart_columns]

                st.line_chart(chart_data)

            else:

                st.info(
                    "No numerical data available for charting."
                )

    else:

        st.info("No financial records available.")


# ==========================================
# 11. PARTNERSHIP EXPLORER
# ==========================================

with partnership_tab:

    st.header("Partnership Explorer")

    st.write(
        "Compare companies and discover potential business relationships."
    )

    if company_count < 2:

        st.warning(
            "At least two companies are required."
        )

    else:

        if st.button(
            "Run Compatibility Analysis",
            type="primary"
        ):

            try:

                with st.spinner(
                    "Analysing company compatibility using NLP..."
                ):

                    new_results = run_compatibility_analysis()

                st.session_state[
                    "compatibility_results"
                ] = new_results

                st.success(
                    f"Analysed {len(new_results)} company pairs."
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Compatibility analysis failed: {error}"
                )

    if results:

        st.divider()

        st.subheader("Partnership Rankings")

        ranking_data = []

        for index, result in enumerate(results, start=1):

            pair_key = (
                result["company_a"]
                + "|||"
                + result["company_b"]
            )

            report = reports_by_pair.get(pair_key)

            ranking_data.append({

                "Rank": index,

                "Company A": result["company_a"],

                "Company B": result["company_b"],

                "Overall Score": result["overall_score"],

                "Business Compatibility":
                    result["business_compatibility_score"],

                "Financial Health":
                    result["financial_health_score"],

                "Strategic Compatibility":
                    result["strategic_compatibility_score"],

                "Best Supported Direction": (
                    report["primary_direction_label"]
                    if report
                    else "Not available"
                ),

                "Relationship Type": (
                    report["primary_relationship"]
                    if report
                    else "Not available"
                ),

                "Assessment": result["recommendation"]

            })

        st.dataframe(
            pd.DataFrame(ranking_data),
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Detailed Partnership Analysis")

        for index, result in enumerate(results):

            pair_key = (
                result["company_a"]
                + "|||"
                + result["company_b"]
            )

            report = reports_by_pair.get(pair_key)

            if report is None:
                continue

            title = (
                f"{result['company_a']} + "
                f"{result['company_b']}"
            )

            with st.expander(title):

                score = result["overall_score"]

                if score is not None:

                    st.metric(
                        "Overall Compatibility",
                        f"{score}/100"
                    )

                else:

                    st.warning(
                        "Insufficient information for a reliable score."
                    )

                st.write(
                    "**Assessment:**",
                    result["recommendation"]
                )

                st.write(
                    "**Best Supported Direction:**",
                    report["primary_direction_label"]
                )

                st.write(
                    "**Relationship Classification:**",
                    report["primary_relationship"]
                )

                st.divider()

                # Three-dimensional scoring

                st.subheader("Compatibility Breakdown")

                component_data = [

                    {
                        "Parameter": "Business Compatibility",
                        "Score": result["business_compatibility_score"],
                        "Weight": "65%"
                    },

                    {
                        "Parameter": "Financial Health",
                        "Score": result["financial_health_score"],
                        "Weight": "20%"
                    },

                    {
                        "Parameter": "Strategic Compatibility",
                        "Score": result["strategic_compatibility_score"],
                        "Weight": "15%"
                    }

                ]

                st.dataframe(
                    pd.DataFrame(component_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.markdown("**Detailed Metrics**")

                detail_data = [

                    {
                        "Parameter": "Industry Complementarity",
                        "Score": result["industry_score"]
                    },

                    {
                        "Parameter": "Geographical Alignment",
                        "Score": result["location_score"]
                    },

                    {
                        "Parameter": (
                            f"{result['company_a']} Financial Health"
                        ),
                        "Score": result["financial_health_a"]
                    },

                    {
                        "Parameter": (
                            f"{result['company_b']} Financial Health"
                        ),
                        "Score": result["financial_health_b"]
                    }

                ]

                st.dataframe(
                    pd.DataFrame(detail_data),
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                # Directional analysis

                st.subheader("Directional Compatibility")

                col1, col2 = st.columns(2)

                col1.metric(

                    f"{result['company_b']} → {result['company_a']}",

                    f"{result['a_to_b_score']}/100"

                    if result["a_to_b_score"] is not None

                    else "Not available"

                )

                col2.metric(

                    f"{result['company_a']} → {result['company_b']}",

                    f"{result['b_to_a_score']}/100"

                    if result["b_to_a_score"] is not None

                    else "Not available"

                )

                reciprocity = result["reciprocity_score"]

                st.write(
                    "**Reciprocity Score:**",
                    f"{reciprocity}/100"
                    if reciprocity is not None
                    else "Not available"
                )

                st.divider()

                # Business opportunities

                st.subheader("Business Opportunity Analysis")

                st.write(
                    report["overall_summary"]
                )

                if report["directions"]:

                    for direction in report["directions"]:

                        st.markdown(
                            f"### {direction['provider']} → "
                            f"{direction['recipient']}"
                        )

                        st.success(
                            direction["evidence_level"]
                            + " classification"
                        )

                        st.write(
                            "**Relationship Type:**",
                            direction["relationship_type"]
                        )

                        st.write(
                            "**Potential Opportunity:**",
                            direction["opportunity"]
                        )

                        st.write(
                            direction["classification_reason"]
                        )

                        st.markdown("**Evidence from Provider:**")

                        for evidence in direction[
                            "provider_classification_evidence"
                        ]:

                            st.write(f"- {evidence}")

                        st.markdown("**Evidence from Recipient:**")

                        for evidence in direction[
                            "recipient_classification_evidence"
                        ]:

                            st.write(f"- {evidence}")

                        st.markdown("**Semantic Matching Evidence:**")

                        for match in direction["semantic_matches"]:

                            st.write(
                                "**Requirement:**",
                                match["requirement"]
                            )

                            st.write(
                                "**Matching Offering:**",
                                match["offering"]
                            )

                            st.write(
                                "**Cosine Similarity:**",
                                match["similarity"]
                            )

                            st.divider()

                else:

                    st.info(
                        "No qualified primary business opportunity identified."
                    )

                # Secondary opportunities

                if report["secondary_overlaps"]:

                    st.divider()

                    st.subheader("Other Possible Relationships")

                    st.caption(
                        "These relationships have supporting indications "
                        "but have not met the primary recommendation criteria."
                    )

                    for direction in report["secondary_overlaps"]:

                        st.markdown(
                            f"#### {direction['provider']} → "
                            f"{direction['recipient']}"
                        )

                        st.write(
                            "**Possible Relationship:**",
                            direction["relationship_type"]
                        )

                        st.write(
                            "**Evidence Level:**",
                            direction["evidence_level"]
                        )

                        st.write(
                            "**Directional Score:**",
                            f"{direction['direction_score']}/100"
                            if direction["direction_score"] is not None
                            else "Not available"
                        )

                        st.write(
                            direction["classification_reason"]
                        )

                st.divider()

                st.subheader("Recommended Due Diligence")

                st.write("""

                - Verify product specifications and technical compatibility.
                - Check manufacturing and supply capacity.
                - Evaluate pricing and commercial terms.
                - Verify financial stability and payment conditions.
                - Review geographical and logistical feasibility.
                - Review legal and regulatory requirements.

                """)

                # PDF download

                pdf_data = create_pdf_report(
                    result,
                    report
                )

                safe_filename = (
                    f"{result['company_a']}_"
                    f"{result['company_b']}_report.pdf"
                ).replace(" ", "_")

                st.download_button(
                    label="Download Partnership Report (PDF)",
                    data=pdf_data,
                    file_name=safe_filename,
                    mime="application/pdf",
                    key=f"download_report_{index}"
                )

        st.caption(
            "Compatibility scores and relationship classifications "
            "are preliminary algorithmic screening indicators. "
            "They do not establish commercial feasibility or guarantee "
            "successful partnerships. Independent due diligence is required."
        )


# ==========================================
# 12. VALIDATION DASHBOARD
# ==========================================

with validation_tab:

    st.header("Recommendation Validation")

    st.write(
        "Evaluate the quality of CompanyConnect's "
        "business partnership recommendations."
    )

    if not results:

        st.warning(
            "Run Compatibility Analysis first in Partnership Explorer."
        )

    else:

        validation_labels = load_validation_labels()

        # =================================
        # VALIDATION SUMMARY
        # =================================

        reviewed_pairs = sum(

            1 for key in reports_by_pair

            if key in validation_labels

        )

        false_positives = sum(

            1 for key in reports_by_pair

            if validation_labels.get(
                key, {}
            ).get("label") == "False Positive"

        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Partnerships",
            len(results)
        )

        col2.metric(
            "Manually Reviewed",
            reviewed_pairs
        )

        col3.metric(
            "False Positives",
            false_positives
        )

        st.divider()

        # =================================
        # CREATE RANKING TABLE
        # =================================

        st.subheader("Partnership Overview")

        ranking_data = []

        for result in results:

            key = (
                result["company_a"]
                + "|||"
                + result["company_b"]
            )

            report = reports_by_pair.get(key, {})

            ranking_data.append({

                "Company A": result["company_a"],

                "Company B": result["company_b"],

                "Overall Score": result["overall_score"],

                "Business Score":
                    result["business_compatibility_score"],

                "Financial Score":
                    result["financial_health_score"],

                "Strategic Score":
                    result["strategic_compatibility_score"],

                "Relationship": report.get(
                    "primary_relationship",
                    "Not classified"
                ),

                "Direction": report.get(
                    "primary_direction_label",
                    "Not available"
                ),

                "Assessment": result["recommendation"],

                "Human Evaluation": validation_labels.get(
                    key, {}
                ).get(
                    "label",
                    "Not Reviewed"
                )

            })

        ranking_df = pd.DataFrame(ranking_data)

        # =================================
        # FILTERS
        # =================================

        st.subheader("Filter Partnerships")

        available_relationships = sorted(

            ranking_df["Relationship"]

            .dropna()

            .unique()

        )

        selected_relationship = st.selectbox(

            "Relationship Category",

            ["All"] + list(available_relationships)

        )

        minimum_score = st.slider(

            "Minimum Compatibility Score",

            min_value=0,

            max_value=100,

            value=0

        )

        filtered_df = ranking_df.copy()

        if selected_relationship != "All":

            filtered_df = filtered_df[

                filtered_df["Relationship"]
                == selected_relationship

            ]

        filtered_df = filtered_df[

            filtered_df["Overall Score"].fillna(-1)
            >= minimum_score

        ]

        st.write(
            f"Showing {len(filtered_df)} partnerships."
        )

        st.dataframe(

            filtered_df,

            use_container_width=True,

            hide_index=True

        )

        # =================================
        # CSV EXPORT
        # =================================

        csv_data = filtered_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(

            "Download Filtered Results (CSV)",

            data=csv_data,

            file_name="companyconnect_validation.csv",

            mime="text/csv"

        )

        st.divider()

        # =================================
        # SCORE COMPARISON
        # =================================

        st.subheader("Score Comparison")

        chart_df = ranking_df[

            [

                "Company A",

                "Company B",

                "Business Score",

                "Financial Score",

                "Strategic Score"

            ]

        ].copy()

        chart_df["Partnership"] = (

            chart_df["Company A"]

            + " + "

            + chart_df["Company B"]

        )

        chart_df = chart_df.set_index(
            "Partnership"
        )

        st.bar_chart(

            chart_df[

                [

                    "Business Score",

                    "Financial Score",

                    "Strategic Score"

                ]

            ].head(15)

        )

        st.divider()

        # =================================
        # HUMAN EVALUATION
        # =================================

        st.subheader("Manually Evaluate Partnerships")

        pair_options = list(reports_by_pair.keys())

        if pair_options:

            selected_pair = st.selectbox(

                "Select a partnership to evaluate",

                pair_options,

                format_func=lambda x: x.replace("|||", " + ")

            )

            selected_report = reports_by_pair[selected_pair]

            selected_result = next(

                result for result in results

                if get_pair_key(result) == selected_pair

            )

            st.markdown("### Partnership Information")

            st.write(
                "**Relationship:**",
                selected_report["primary_relationship"]
            )

            st.write(
                "**Best Supported Direction:**",
                selected_report["primary_direction_label"]
            )

            st.write(
                "**Overall Score:**",
                selected_result["overall_score"]
            )

            st.write(
                "**Business Compatibility:**",
                selected_result["business_compatibility_score"]
            )

            st.write(
                "**Financial Health:**",
                selected_result["financial_health_score"]
            )

            st.write(
                "**Strategic Compatibility:**",
                selected_result["strategic_compatibility_score"]
            )

            # =================================
            # SUPPORTING EVIDENCE
            # =================================

            st.markdown("### Supporting Evidence")

            if selected_report["directions"]:

                for direction in selected_report["directions"]:

                    st.write(

                        f"**{direction['provider']} → "
                        f"{direction['recipient']}**"

                    )

                    st.write(
                        direction["classification_reason"]
                    )

                    for evidence in direction[
                        "provider_classification_evidence"
                    ]:

                        st.write(
                            f"- Provider: {evidence}"
                        )

                    for evidence in direction[
                        "recipient_classification_evidence"
                    ]:

                        st.write(
                            f"- Recipient: {evidence}"
                        )

            else:

                st.info(
                    "No qualified primary opportunity identified."
                )

            # =================================
            # MANUAL RATING
            # =================================

            st.divider()

            st.markdown("### Your Evaluation")

            evaluation_options = [

                "Strong Match",

                "Moderate Match",

                "Weak Match",

                "False Positive",

                "Needs More Information"

            ]

            existing_evaluation = validation_labels.get(
                selected_pair,
                {}
            )

            previous_label = existing_evaluation.get(
                "label",
                "Needs More Information"
            )

            selected_label = st.selectbox(

                "How accurate is this recommendation?",

                evaluation_options,

                index=evaluation_options.index(
                    previous_label
                ) if previous_label in evaluation_options else 4,

                key="human_evaluation"

            )

            notes = st.text_area(

                "Evaluation Notes",

                value=existing_evaluation.get(
                    "notes",
                    ""
                ),

                placeholder=(
                    "Explain why this recommendation is "
                    "strong, weak or incorrect."
                )

            )

            if st.button("Save Evaluation"):

                validation_labels[selected_pair] = {

                    "label": selected_label,

                    "notes": notes,

                    "reviewed_on": datetime.now().isoformat(
                        timespec="seconds"
                    )

                }

                try:

                    save_validation_labels(
                        validation_labels
                    )

                    st.success(
                        "Evaluation saved successfully!"
                    )

                    st.rerun()

                except OSError as error:

                    st.error(
                        f"Could not save evaluation: {error}"
                    )

        else:

            st.info(
                "No partnership reports are available."
            )

        st.divider()

        # =================================
        # EVALUATION DISTRIBUTION
        # =================================

        st.subheader("Evaluation Distribution")

        validation_labels = load_validation_labels()

        if validation_labels:

            evaluation_counts = {}

            for item in validation_labels.values():

                label = item["label"]

                evaluation_counts[label] = (

                    evaluation_counts.get(label, 0) + 1

                )

            evaluation_df = pd.DataFrame(

                list(evaluation_counts.items()),

                columns=[

                    "Evaluation",

                    "Number of Partnerships"

                ]

            )

            st.bar_chart(

                evaluation_df.set_index(
                    "Evaluation"
                )

            )

        else:

            st.info(
                "No partnerships have been manually evaluated yet."
            )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "CompanyConnect | Intelligent Business Partnership Analysis"
)
