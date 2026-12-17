import unittest

from compatibility_engine import (
    extract_concepts,
    calculate_directional_match,
    calculate_financial_health,
    compare_companies
)


class TestCompanyConnect(unittest.TestCase):

    # Test 1: Business concept extraction

    def test_battery_detection(self):

        text = "We manufacture lithium-ion battery packs."

        concepts = extract_concepts(text)

        self.assertIn("battery", concepts)


    # Test 2: Directional compatibility

    def test_directional_matching(self):

        requirements = "We require battery suppliers."

        offerings = "We manufacture lithium-ion batteries."

        result = calculate_directional_match(
            requirements,
            offerings
        )

        self.assertGreater(result["score"], 0)

        self.assertIn(
            "battery",
            result["matched_concepts"]
        )


    # Test 3: Financial health calculation

    def test_financial_health(self):

        records = [

            {
                "financial_year": "2024-25",
                "revenue": 100,
                "net_profit": 15,
                "total_assets": 80,
                "total_debt": 20,
                "operating_cash_flow": 12
            }

        ]

        score = calculate_financial_health(records)

        self.assertIsNotNone(score)

        self.assertGreaterEqual(score, 0)

        self.assertLessEqual(score, 100)


    # Test 4: Complete company comparison

    def test_company_comparison(self):

        company_a = {

            "company_name": "Asterion Mobility",

            "industry": "Automotive",

            "products": "Electric vehicles",

            "capabilities": "Vehicle manufacturing",

            "requirements": "Battery suppliers",

            "objectives": "Expand EV production",

            "location": "Pune, Maharashtra"

        }

        company_b = {

            "company_name": "VoltForge Energy",

            "industry": "Battery manufacturing",

            "products": "Lithium-ion battery packs",

            "capabilities": "Battery manufacturing",

            "requirements": "EV manufacturers",

            "objectives": "Expand automotive customers",

            "location": "Nashik, Maharashtra"

        }

        financial_records = [

            {
                "company_name": "Asterion Mobility",
                "financial_year": "2024-25",
                "revenue": 136,
                "net_profit": 9.5,
                "total_assets": 154,
                "total_debt": 34,
                "operating_cash_flow": 12
            },

            {
                "company_name": "VoltForge Energy",
                "financial_year": "2024-25",
                "revenue": 103,
                "net_profit": 7.4,
                "total_assets": 116,
                "total_debt": 23,
                "operating_cash_flow": 10
            }

        ]

        result = compare_companies(
            company_a,
            company_b,
            financial_records
        )

        self.assertIsNotNone(result["overall_score"])

        self.assertGreater(
            result["overall_score"],
            0
        )

        self.assertIn(
            "battery",
            result["a_to_b_matches"]
        )


if __name__ == "__main__":

    unittest.main()