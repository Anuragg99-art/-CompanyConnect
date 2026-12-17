import re
from itertools import combinations

from database import get_companies, get_financial_records

from semantic_matcher import semantic_directional_match


# =====================================
# 1. BUSINESS CONCEPTS
# =====================================

CONCEPT_PATTERNS = {

    "battery": r"\b(batter(?:y|ies)|lithium[- ]?ion)\b",

    "mobility": r"\b(automotive|mobility|vehicles?|electric vehicles?|evs?)\b",

    "logistics": r"\b(logistics|transportation|warehousing|distribution network)\b",

    "solar_energy": r"\b(solar|photovoltaic|renewable energy)\b",

    "charging": r"\b(charging stations?|charging infrastructure)\b",

    "semiconductors": r"\b(semiconductors?|microchips?|chip manufacturing)\b",

    "software": r"\b(software|technology platform|software development)\b",

    "manufacturing": r"\b(manufacturing|production|factory|fabrication)\b",

    "recycling": r"\b(recycling|material recovery|waste processing)\b",

    "raw_materials": r"\b(raw materials|mining|mineral processing)\b",

    "distribution": r"\b(distribution|dealerships|resellers|retail network)\b",

    "financing": r"\b(financing|working capital|business loans|funding)\b"

}


RELATIONSHIP_TYPES = {

    "battery": "Battery supply or technology partnership",

    "mobility": "Automotive and mobility partnership",

    "logistics": "Logistics and distribution partnership",

    "solar_energy": "Renewable energy partnership",

    "charging": "EV charging infrastructure partnership",

    "semiconductors": "Semiconductor supply partnership",

    "software": "Technology integration partnership",

    "manufacturing": "Manufacturing collaboration",

    "recycling": "Recycling and material recovery partnership",

    "raw_materials": "Raw material supply partnership",

    "distribution": "Distribution partnership",

    "financing": "Financial or funding partnership"

}


# =====================================
# 2. INDUSTRY CLASSIFICATION
# =====================================

INDUSTRY_PATTERNS = {

    "automotive": r"\b(automotive|mobility|vehicles?|evs?)\b",

    "energy": r"\b(energy|battery|solar|renewable|power)\b",

    "logistics": r"\b(logistics|transportation|supply chain|warehousing)\b",

    "electronics": r"\b(electronics|semiconductors|microchips)\b",

    "recycling": r"\b(recycling|sustainability|waste management|circular economy)\b",

    "technology": r"\b(software|technology|cloud|saas|information technology)\b",

    "manufacturing": r"\b(manufacturing|steel|industrial production|fabrication)\b",

    "packaging": r"\b(packaging|packing materials)\b",

    "finance": r"\b(finance|financial services|banking|lending|capital)\b"

}


# Industry pairs with potential strategic complementarity.
# These are preliminary business-domain heuristics.

INDUSTRY_SYNERGIES = {

    ("automotive", "energy"): 95,

    ("automotive", "logistics"): 90,

    ("automotive", "electronics"): 90,

    ("automotive", "recycling"): 90,

    ("automotive", "manufacturing"): 85,

    ("automotive", "packaging"): 75,

    ("automotive", "finance"): 65,

    ("energy", "recycling"): 95,

    ("energy", "electronics"): 85,

    ("energy", "logistics"): 80,

    ("energy", "manufacturing"): 85,

    ("energy", "finance"): 70,

    ("logistics", "manufacturing"): 90,

    ("logistics", "packaging"): 90,

    ("logistics", "technology"): 85,

    ("electronics", "manufacturing"): 90,

    ("electronics", "packaging"): 85,

    ("recycling", "manufacturing"): 85,

    ("manufacturing", "packaging"): 85,

    ("finance", "manufacturing"): 70,

    ("finance", "logistics"): 70,

    ("finance", "energy"): 70

}


# =====================================
# 3. EXTRACT BUSINESS CONCEPTS
# =====================================

def extract_concepts(text):

    if not text:

        return set()

    text = str(text).lower()

    concepts = set()

    for concept, pattern in CONCEPT_PATTERNS.items():

        if re.search(pattern, text):

            concepts.add(concept)

    return concepts


# =====================================
# 4. KEYWORD MATCHING
# =====================================

def calculate_directional_match(requirements, offerings):

    if not requirements or not str(requirements).strip():

        return {
            "score": None,
            "matched_concepts": []
        }

    required = extract_concepts(requirements)

    offered = extract_concepts(offerings)

    if not required:

        stopwords = {

            "that", "this", "with", "from", "their",
            "they", "company", "looking", "seeking",
            "require", "requires", "need", "needs",
            "supplier", "suppliers", "partner",
            "partners", "provide", "providing",
            "business", "services", "products"

        }

        required = {

            word for word in re.findall(
                r"\b[a-z]{4,}\b",
                requirements.lower()
            )

            if word not in stopwords

        }

        offered = {

            word for word in re.findall(
                r"\b[a-z]{4,}\b",
                str(offerings).lower()
            )

            if word not in stopwords

        }

    matched = required.intersection(offered)

    if not required:

        score = None

    else:

        score = round(
            len(matched) / len(required) * 100,
            2
        )

    return {

        "score": score,

        "matched_concepts": sorted(matched)

    }


# =====================================
# 5. COMBINE KEYWORD AND SEMANTIC SCORES
# =====================================

def combine_scores(keyword_result, semantic_result):

    keyword_score = keyword_result["score"]

    semantic_score = semantic_result["score"]

    if keyword_score is not None and semantic_score is not None:

        score = (

            0.35 * keyword_score

            + 0.65 * semantic_score

        )

    elif semantic_score is not None:

        score = semantic_score

    else:

        score = keyword_score

    return {

        "score": round(score, 2) if score is not None else None,

        "matched_concepts": keyword_result["matched_concepts"],

        "semantic_score": semantic_score,

        "semantic_matches": semantic_result["matches"]

    }


# =====================================
# 6. BUSINESS COMPATIBILITY
# =====================================

def calculate_business_compatibility(a_to_b, b_to_a):

    scores = [

        score for score in [

            a_to_b["score"],

            b_to_a["score"]

        ]

        if score is not None

    ]

    if not scores:

        return None

    # Prioritise the strongest commercial opportunity.
    # One-sided supplier-buyer relationships are valid.

    return round(max(scores), 2)


# =====================================
# 7. INDUSTRY COMPLEMENTARITY
# =====================================

def identify_industry(industry):

    if not industry:

        return None

    industry = str(industry).lower()

    for category, pattern in INDUSTRY_PATTERNS.items():

        if re.search(pattern, industry):

            return category

    return None


def calculate_industry_score(industry_a, industry_b):

    sector_a = identify_industry(industry_a)

    sector_b = identify_industry(industry_b)

    if not sector_a or not sector_b:

        return None

    if sector_a == sector_b:

        return 75.0

    pair = tuple(sorted([sector_a, sector_b]))

    return INDUSTRY_SYNERGIES.get(pair, 50.0)


# =====================================
# 8. GEOGRAPHICAL COMPATIBILITY
# =====================================

def calculate_location_score(location_a, location_b):

    if not location_a or not location_b:

        return None

    a = [

        part.strip().lower()

        for part in str(location_a).split(",")

    ]

    b = [

        part.strip().lower()

        for part in str(location_b).split(",")

    ]

    if a[0] == b[0]:

        return 100.0

    if len(a) > 1 and len(b) > 1 and a[1] == b[1]:

        return 80.0

    return 55.0


# =====================================
# 9. STRATEGIC COMPATIBILITY
# =====================================

def calculate_strategic_compatibility(

    industry_score,

    location_score

):

    factors = [

        (industry_score, 0.65),

        (location_score, 0.35)

    ]

    available = [

        (score, weight)

        for score, weight in factors

        if score is not None

    ]

    if not available:

        return None

    total_weight = sum(
        weight for _, weight in available
    )

    strategic_score = sum(

        score * weight

        for score, weight in available

    ) / total_weight

    return round(strategic_score, 2)


# =====================================
# 10. FINANCIAL HEALTH
# =====================================

def calculate_financial_health(records):

    if not records:

        return None

    available_years = [

        str(record["financial_year"])

        for record in records

        if record.get("financial_year") is not None

    ]

    if not available_years:

        return None

    latest_year = max(available_years)

    latest_records = [

        record for record in records

        if str(record.get("financial_year")) == latest_year

    ]

    # Combine metrics from different financial sheets.

    latest = {}

    for record in latest_records:

        for key, value in record.items():

            if value is not None:

                latest[key] = value

    components = []

    net_profit = latest.get("net_profit")

    revenue = latest.get("revenue")

    assets = latest.get("total_assets")

    debt = latest.get("total_debt")

    cash_flow = latest.get("operating_cash_flow")

    # Profitability

    if net_profit is not None:

        components.append(
            (100 if net_profit > 0 else 0, 0.30)
        )

    # Profit margin

    if net_profit is not None and revenue is not None and revenue > 0:

        margin = net_profit / revenue

        margin_score = max(
            0,
            min(100, margin / 0.15 * 100)
        )

        components.append(
            (margin_score, 0.30)
        )

    # Debt-to-assets

    if debt is not None and assets is not None and assets > 0:

        debt_ratio = debt / assets

        debt_score = max(
            0,
            min(100, (1 - debt_ratio) * 100)
        )

        components.append(
            (debt_score, 0.25)
        )

    # Operating cash flow

    if cash_flow is not None:

        cash_score = 100 if cash_flow > 0 else 0

        components.append(
            (cash_score, 0.15)
        )

    if not components:

        return None

    total_weight = sum(
        weight for _, weight in components
    )

    health_score = sum(

        score * weight

        for score, weight in components

    ) / total_weight

    return round(health_score, 2)


# =====================================
# 11. FINANCIAL HEALTH OF BOTH COMPANIES
# =====================================

def calculate_pair_financial_health(

    records_a,

    records_b

):

    health_a = calculate_financial_health(records_a)

    health_b = calculate_financial_health(records_b)

    available = [

        score for score in [health_a, health_b]

        if score is not None

    ]

    if not available:

        combined = None

    else:

        combined = round(
            sum(available) / len(available),
            2
        )

    return {

        "company_a_health": health_a,

        "company_b_health": health_b,

        "combined_health": combined

    }


# =====================================
# 12. COMPLETE COMPANY COMPARISON
# =====================================

def compare_companies(

    company_a,

    company_b,

    financial_records

):

    name_a = company_a["company_name"]

    name_b = company_b["company_name"]

    # ---------------------------------
    # ACTUAL BUSINESS OFFERINGS
    # ---------------------------------

    offers_a = " ".join([

        str(company_a.get("products") or ""),

        str(company_a.get("capabilities") or "")

    ])

    offers_b = " ".join([

        str(company_b.get("products") or ""),

        str(company_b.get("capabilities") or "")

    ])

    # ---------------------------------
    # EXPLICIT BUSINESS REQUIREMENTS
    # ---------------------------------

    requirements_a = str(
        company_a.get("requirements") or ""
    )

    requirements_b = str(
        company_b.get("requirements") or ""
    )

    # ---------------------------------
    # KEYWORD MATCHING
    # ---------------------------------

    a_to_b_keyword = calculate_directional_match(

        requirements_a,

        offers_b

    )

    b_to_a_keyword = calculate_directional_match(

        requirements_b,

        offers_a

    )

    # ---------------------------------
    # SEMANTIC MATCHING
    # ---------------------------------

    a_to_b_semantic = semantic_directional_match(

        requirements_a,

        offers_b

    )

    b_to_a_semantic = semantic_directional_match(

        requirements_b,

        offers_a

    )

    # ---------------------------------
    # HYBRID MATCHING
    # ---------------------------------

    a_to_b = combine_scores(

        a_to_b_keyword,

        a_to_b_semantic

    )

    b_to_a = combine_scores(

        b_to_a_keyword,

        b_to_a_semantic

    )

    # ---------------------------------
    # BUSINESS COMPATIBILITY
    # ---------------------------------

    business_score = calculate_business_compatibility(

        a_to_b,

        b_to_a

    )

    # Directional scores

    directional_scores = [

        score for score in [

            a_to_b["score"],

            b_to_a["score"]

        ]

        if score is not None

    ]

    # Reciprocity

    if len(directional_scores) == 2:

        reciprocity_score = min(directional_scores)

    else:

        reciprocity_score = None

    # Primary direction

    if not directional_scores:

        primary_direction = "Not established"

        primary_matches = []

    elif (

        a_to_b["score"] is not None

        and (

            b_to_a["score"] is None

            or a_to_b["score"] >= b_to_a["score"]

        )

    ):

        primary_direction = f"{name_b} → {name_a}"

        primary_matches = a_to_b["matched_concepts"]

    else:

        primary_direction = f"{name_a} → {name_b}"

        primary_matches = b_to_a["matched_concepts"]

    # ---------------------------------
    # STRATEGIC COMPONENTS
    # ---------------------------------

    industry_score = calculate_industry_score(

        company_a.get("industry"),

        company_b.get("industry")

    )

    location_score = calculate_location_score(

        company_a.get("location"),

        company_b.get("location")

    )

    strategic_score = calculate_strategic_compatibility(

        industry_score,

        location_score

    )

    # ---------------------------------
    # FINANCIAL HEALTH
    # ---------------------------------

    records_a = [

        record for record in financial_records

        if record["company_name"] == name_a

    ]

    records_b = [

        record for record in financial_records

        if record["company_name"] == name_b

    ]

    financial_health = calculate_pair_financial_health(

        records_a,

        records_b

    )

    financial_score = financial_health["combined_health"]

    # ---------------------------------
    # OVERALL SCREENING SCORE
    # ---------------------------------

    factors = [

        (business_score, 0.65),

        (financial_score, 0.20),

        (strategic_score, 0.15)

    ]

    available = [

        (score, weight)

        for score, weight in factors

        if score is not None

    ]

    if business_score is None:

        overall_score = None

    else:

        total_weight = sum(
            weight for _, weight in available
        )

        overall_score = round(

            sum(

                score * weight

                for score, weight in available

            ) / total_weight,

            2

        )

    # ---------------------------------
    # RELATIONSHIP IDENTIFICATION
    # ---------------------------------

    matched = primary_matches

    generic_concepts = {

        "mobility",

        "manufacturing"

    }

    relationship_concepts = [

        concept for concept in matched

        if concept not in generic_concepts

    ]

    if not relationship_concepts:

        relationship_concepts = matched

    relationship_types = [

        RELATIONSHIP_TYPES[concept]

        for concept in relationship_concepts

        if concept in RELATIONSHIP_TYPES

    ]

    if relationship_types:

        relationship = ", ".join(relationship_types)

    elif business_score is not None:

        relationship = "Potential complementary business partnership"

    else:

        relationship = "No clear relationship identified"

    # ---------------------------------
    # RECOMMENDATION
    # ---------------------------------

    if overall_score is None:

        recommendation = "Insufficient business information"

    elif overall_score >= 75:

        recommendation = "Strong potential"

    elif overall_score >= 55:

        recommendation = "Moderate potential"

    else:

        recommendation = "Low potential"

    # ---------------------------------
    # RETURN COMPLETE ANALYSIS
    # ---------------------------------

    return {

        "company_a": name_a,

        "company_b": name_b,

        "overall_score": overall_score,

        "business_compatibility_score": business_score,

        "financial_health_score": financial_score,

        "financial_health_a": financial_health["company_a_health"],

        "financial_health_b": financial_health["company_b_health"],

        "strategic_compatibility_score": strategic_score,

        "industry_score": industry_score,

        "location_score": location_score,

        "a_to_b_score": a_to_b["score"],

        "b_to_a_score": b_to_a["score"],

        "a_to_b_matches": a_to_b["matched_concepts"],

        "b_to_a_matches": b_to_a["matched_concepts"],

        "a_to_b_semantic_score": a_to_b["semantic_score"],

        "b_to_a_semantic_score": b_to_a["semantic_score"],

        "a_to_b_semantic_matches": a_to_b["semantic_matches"],

        "b_to_a_semantic_matches": b_to_a["semantic_matches"],

        "matched_concepts": matched,

        "primary_direction": primary_direction,

        "reciprocity_score": reciprocity_score,

        "relationship": relationship,

        "recommendation": recommendation

    }


# =====================================
# 13. ANALYSE ALL COMPANY PAIRS
# =====================================

def run_compatibility_analysis():

    companies = get_companies()

    financial_records = get_financial_records()

    results = []

    for company_a, company_b in combinations(companies, 2):

        result = compare_companies(

            company_a,

            company_b,

            financial_records

        )

        results.append(result)

    results.sort(

        key=lambda x: (

            x["overall_score"] is not None,

            x["overall_score"] or 0

        ),

        reverse=True

    )

    return results