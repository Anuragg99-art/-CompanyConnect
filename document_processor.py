import fitz
import pandas as pd
import re


# 1. Extract PDF text
def extract_pdf_text(pdf_path):

    with fitz.open(pdf_path) as document:

        text = ""

        for page in document:
            text += page.get_text() + "\n"

    if not text.strip():
        raise ValueError("No readable text found in PDF.")

    return text


# 2. Extract structured information from PDF
def extract_company_details(text):

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    company_name = lines[0]

    headings = [
        "company overview",
        "industry and business model",
        "products and services",
        "locations and footprint",
        "capabilities",
        "current requirements",
        "strategic objectives",
        "profitability history",
        "partnership preferences"
    ]

    sections = {}
    current_section = None

    for line in lines[1:]:

        heading = line.casefold()

        if heading in headings:

            current_section = heading.replace(" ", "_")
            sections[current_section] = []

        elif current_section:

            sections[current_section].append(line)

    # Combine paragraphs belonging to each heading
    sections = {
        key: " ".join(value)
        for key, value in sections.items()
    }

    # Extract additional information using regular expressions
    normalized_text = re.sub(r"\s+", " ", text)

    profitable = re.search(
        r"(\d+)\s+consecutive profitable financial years",
        normalized_text,
        re.IGNORECASE
    )

    location = re.search(
        r"headquartered in ([^.]+)",
        normalized_text,
        re.IGNORECASE
    )

    operating_years = re.search(
        r"operated for (\d+)\s+years",
        normalized_text,
        re.IGNORECASE
    )

    company_details = {

        "company_name": company_name,

        "industry": sections.get("industry_and_business_model"),

        "products": sections.get("products_and_services"),

        "location": location.group(1).strip() if location else None,

        "years_operating": int(operating_years.group(1)) if operating_years else None,

        "years_profitable": int(profitable.group(1)) if profitable else None,

        "capabilities": sections.get("capabilities"),

        "requirements": sections.get("current_requirements"),

        "objectives": sections.get("strategic_objectives"),

        "partnership_preferences": sections.get("partnership_preferences")
    }

    return company_details


# 3. Extract financial information from Excel
def extract_excel_data(excel_path):

    workbook = pd.ExcelFile(excel_path)

    financial_data = {}

    for sheet_name in workbook.sheet_names:

        raw = pd.read_excel(
            workbook,
            sheet_name=sheet_name,
            header=None
        )

        # Find the actual header row
        header_row = None

        for index, row in raw.iterrows():

            values = [
                str(value).strip().lower()
                for value in row.values
                if pd.notna(value)
            ]

            if "year" in values:
                header_row = index
                break

        if header_row is None:
            continue

        # Extract notes above the financial table
        notes = []

        for _, row in raw.iloc[:header_row].iterrows():

            note = " ".join(
                str(value).strip()
                for value in row.values
                if pd.notna(value)
            )

            if note:
                notes.append(note)

        # Read the actual financial table
        df = pd.read_excel(
            workbook,
            sheet_name=sheet_name,
            header=header_row
        )

        df.columns = [
            str(column).strip().lower().replace(" ", "_")
            for column in df.columns
        ]

        df = df.dropna(how="all")
        df = df.dropna(axis=1, how="all")

        if "year" not in df.columns:
            continue

        # Convert financial columns into numerical values
        for column in df.columns:

            if column != "year":

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        df = df.dropna(subset=["year"])

        history = []

        for record in df.to_dict(orient="records"):

            cleaned_record = {}

            for key, value in record.items():

                if pd.isna(value):
                    value = None

                elif hasattr(value, "item"):
                    value = value.item()

                cleaned_record[key] = value

            history.append(cleaned_record)

        financial_data[sheet_name] = {

            "unit_note": " | ".join(notes),

            "history": history,

            "latest": history[-1] if history else None
        }

    if not financial_data:

        raise ValueError(
            "No financial table with a Year column was found."
        )

    return financial_data


# 4. Build the complete company profile
def process_company_documents(pdf_path, excel_path):

    description_text = extract_pdf_text(pdf_path)

    company_details = extract_company_details(description_text)

    financial_sheets = extract_excel_data(excel_path)

    main_sheet = next(iter(financial_sheets.values()))

    latest = main_sheet["latest"] or {}

    company_profile = {

        "company_name": company_details["company_name"],

        "description": company_details,

        "financials": {

            "latest_year": latest.get("year"),

            "latest_year_data": latest,

            "historical_data": main_sheet["history"],

            "unit_note": main_sheet["unit_note"],

            "all_sheets": financial_sheets
        }
    }

    return company_profile