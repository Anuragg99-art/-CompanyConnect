import sqlite3
import json
import re


DB_NAME = "companyconnect.db"


# 1. Connect to database
def get_connection():

    connection = sqlite3.connect(DB_NAME)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# 2. Create database tables
def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    # Company information table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (

            company_id INTEGER PRIMARY KEY AUTOINCREMENT,

            company_name TEXT UNIQUE NOT NULL,

            industry TEXT,

            location TEXT,

            years_operating INTEGER,

            years_profitable INTEGER,

            products TEXT,

            capabilities TEXT,

            requirements TEXT,

            objectives TEXT,

            partnership_preferences TEXT,

            description_json TEXT
        )
    """)

    # Financial information table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS financial_records (

            record_id INTEGER PRIMARY KEY AUTOINCREMENT,

            company_id INTEGER,

            sheet_name TEXT,

            financial_year TEXT,

            revenue REAL,

            net_profit REAL,

            total_assets REAL,

            total_liabilities REAL,

            total_debt REAL,

            operating_cash_flow REAL,

            unit_note TEXT,

            raw_data_json TEXT,

            FOREIGN KEY(company_id)
                REFERENCES companies(company_id),

            UNIQUE(company_id, sheet_name, financial_year)
        )
    """)

    connection.commit()

    connection.close()


# 3. Convert values into text for database storage
def convert_to_text(value):

    if value is None:
        return None

    if isinstance(value, (dict, list)):

        return json.dumps(value)

    return str(value)


# 4. Find financial columns even if their names vary
def find_metric(record, possible_names):

    normalized = {
        re.sub(r"[^a-z0-9]+", "_", str(key).lower()).strip("_"): value
        for key, value in record.items()
    }

    for name in possible_names:

        for key, value in normalized.items():

            if key == name or key.startswith(name + "_"):

                return value

    return None


# 5. Convert financial values into numbers
def to_number(value):

    if value is None:
        return None

    try:

        if isinstance(value, str):
            value = value.replace(",", "").strip()

        return float(value)

    except (ValueError, TypeError):

        return None


# 6. Save company information
def save_company_profile(profile):

    connection = get_connection()

    cursor = connection.cursor()

    details = profile.get("description", {})

    company_name = (
        profile.get("company_name")
        or details.get("company_name")
    )

    if not company_name:
        raise ValueError("Company name is missing.")

    cursor.execute("""
        INSERT INTO companies (

            company_name,
            industry,
            location,
            years_operating,
            years_profitable,
            products,
            capabilities,
            requirements,
            objectives,
            partnership_preferences,
            description_json

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(company_name) DO UPDATE SET

            industry = excluded.industry,
            location = excluded.location,
            years_operating = excluded.years_operating,
            years_profitable = excluded.years_profitable,
            products = excluded.products,
            capabilities = excluded.capabilities,
            requirements = excluded.requirements,
            objectives = excluded.objectives,
            partnership_preferences = excluded.partnership_preferences,
            description_json = excluded.description_json

    """, (

        company_name,

        convert_to_text(details.get("industry")),

        convert_to_text(details.get("location")),

        details.get("years_operating"),

        details.get("years_profitable"),

        convert_to_text(details.get("products")),

        convert_to_text(details.get("capabilities")),

        convert_to_text(details.get("requirements")),

        convert_to_text(details.get("objectives")),

        convert_to_text(details.get("partnership_preferences")),

        json.dumps(details, ensure_ascii=False)

    ))

    # Retrieve company ID
    cursor.execute(
        "SELECT company_id FROM companies WHERE company_name = ?",
        (company_name,)
    )

    company_id = cursor.fetchone()["company_id"]

    # 7. Save financial information
    financials = profile.get("financials", {})

    all_sheets = financials.get("all_sheets", {})

    if not all_sheets:

        all_sheets = {
            "main": {
                "history": financials.get("historical_data", []),
                "unit_note": financials.get("unit_note", "")
            }
        }

    for sheet_name, sheet_data in all_sheets.items():

        history = sheet_data.get("history", [])

        unit_note = sheet_data.get("unit_note", "")

        for record in history:

            year = record.get("year")

            if year is None:
                continue

            cursor.execute("""
                INSERT INTO financial_records (

                    company_id,
                    sheet_name,
                    financial_year,
                    revenue,
                    net_profit,
                    total_assets,
                    total_liabilities,
                    total_debt,
                    operating_cash_flow,
                    unit_note,
                    raw_data_json

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

                ON CONFLICT(company_id, sheet_name, financial_year)
                DO UPDATE SET

                    revenue = excluded.revenue,
                    net_profit = excluded.net_profit,
                    total_assets = excluded.total_assets,
                    total_liabilities = excluded.total_liabilities,
                    total_debt = excluded.total_debt,
                    operating_cash_flow = excluded.operating_cash_flow,
                    unit_note = excluded.unit_note,
                    raw_data_json = excluded.raw_data_json

            """, (

                company_id,

                sheet_name,

                str(year),

                to_number(find_metric(record, ["revenue", "annual_revenue"])),

                to_number(find_metric(record, ["net_profit", "net_income", "profit_after_tax"])),

                to_number(find_metric(record, ["total_assets", "assets"])),

                to_number(find_metric(record, ["total_liabilities", "liabilities"])),

                to_number(find_metric(record, ["total_debt", "borrowings", "debt"])),

                to_number(find_metric(record, ["operating_cash_flow", "cash_flow_from_operations"])),

                unit_note,

                json.dumps(record, ensure_ascii=False)

            ))

    connection.commit()

    connection.close()


# 8. Retrieve all companies
def get_companies():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM companies")

    records = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return records


# 9. Retrieve financial information
def get_financial_records():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
    companies.company_name,
    financial_records.sheet_name,
    financial_records.financial_year,
    financial_records.revenue,
    financial_records.net_profit,
    financial_records.total_assets,
    financial_records.total_liabilities,
    financial_records.total_debt,
    financial_records.operating_cash_flow

FROM financial_records

JOIN companies

ON companies.company_id = financial_records.company_id

ORDER BY companies.company_name, financial_records.financial_year
    """)

    records = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return records