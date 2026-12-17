import re

from compatibility_engine import CONCEPT_PATTERNS


# =====================================
# 1. CONFIGURATION
# =====================================

MIN_DIRECTION_SCORE = 40


# =====================================
# 2. RELATIONSHIP CLASSIFICATION RULES
# =====================================

RELATIONSHIP_RULES = [

    {
        "type": "Joint Venture / Co-development",

        "provider_patterns": [
            r"\bjoint venture\b",
            r"\bco-develop\w*\b",
            r"\bjointly develop\w*\b",
            r"\bstrategic alliance\b"
        ],

        "recipient_patterns": [
            r"\bjoint venture\b",
            r"\bco-develop\w*\b",
            r"\bjointly develop\w*\b",
            r"\bstrategic alliance\b"
        ]
    },

    {
        "type": "Battery Recycling & Circular Economy Partnership",

        "provider_patterns": [
            r"\bbattery recycling\b",
            r"\brecycling of batteries\b",
            r"\brecovered black mass\b",
            r"\bmaterial recovery\b",
            r"\bnickel and cobalt recovery\b",
            r"\bbattery collection\b"
        ],

        "recipient_patterns": [
            r"\blifecycle[- ]support\b",
            r"\bbattery recycling\b",
            r"\bend[- ]of[- ]life battery\b",
            r"\bbattery take[- ]back\b",
            r"\bmaterial recovery\b",
            r"\bbattery disposal\b"
        ]
    },

    {
        "type": "Battery Pack Supplier-Buyer Partnership",

        "provider_patterns": [
            r"\blithium[- ]ion battery packs?\b",
            r"\bbattery packs?\b",
            r"\bbattery cells?\b",
            r"\bbattery modules?\b",
            r"\bbattery[- ]management[- ]systems?\b"
        ],

        "recipient_patterns": [
            r"\bbattery packs?\b",
            r"\bbattery cells?\b",
            r"\bbattery modules?\b",
            r"\bbattery[- ]management[- ]systems?\b",
            r"\bbattery suppliers?\b"
        ],

        "recipient_intent_patterns": [
            r"\bseeking\b",
            r"\brequir\w*\b",
            r"\bneed\w*\b",
            r"\bsupplier\w*\b",
            r"\bsourc\w*\b",
            r"\bprocur\w*\b",
            r"\bpurchas\w*\b"
        ]
    },

    {
        "type": "Logistics & Supply Chain Partnership",

        "provider_patterns": [
            r"\blogistics services?\b",
            r"\btransportation services?\b",
            r"\bfreight management\b",
            r"\bwarehousing\b",
            r"\bsupply chain management\b",
            r"\bdistribution logistics\b"
        ],

        "recipient_patterns": [
            r"\blogistics\b",
            r"\btransportation\b",
            r"\bfreight\b",
            r"\bwarehousing\b",
            r"\bsupply chain\b"
        ]
    },

    {
        "type": "Technology Integration Partnership",

        "provider_patterns": [
            r"\bsoftware solutions?\b",
            r"\benterprise software\b",
            r"\bcloud services?\b",
            r"\bsaas\b",
            r"\berp systems?\b",
            r"\bdata analytics\b",
            r"\bai platforms?\b",
            r"\bdigital platforms?\b",
            r"\bit services?\b"
        ],

        "recipient_patterns": [
            r"\bsoftware\b",
            r"\bdigital platforms?\b",
            r"\bcloud solutions?\b",
            r"\berp systems?\b",
            r"\bdata analytics\b",
            r"\bautomation systems?\b",
            r"\btechnology integration\b"
        ]
    },

    {
        "type": "Manufacturing & Production Partnership",

        "provider_patterns": [
            r"\bcontract manufacturing\b",
            r"\bassembly capacity\b",
            r"\bproduction capacity\b",
            r"\bfabrication services?\b",
            r"\bmanufacturing services?\b",
            r"\bcnc machining\b"
        ],

        "recipient_patterns": [
            r"\bcontract manufacturing\b",
            r"\boutsourc\w* production\b",
            r"\bmanufacturing capacity\b",
            r"\bproduction capacity\b",
            r"\bassembly capacity\b",
            r"\bfabrication capacity\b"
        ]
    },

    {
        "type": "Distribution & Market Access Partnership",

        "provider_patterns": [
            r"\bdistribution networks?\b",
            r"\bdealer networks?\b",
            r"\bretail networks?\b",
            r"\bwholesale distribution\b",
            r"\breseller networks?\b",
            r"\bmarket access services?\b"
        ],

        "recipient_patterns": [
            r"\bdistribution channels?\b",
            r"\bdealer networks?\b",
            r"\bmarket access\b",
            r"\breseller networks?\b",
            r"\bmarket expansion\b",
            r"\bretail distribution\b"
        ]
    },

    {
        "type": "Strategic Investment Partnership",

        "provider_patterns": [
            r"\bventure capital\b",
            r"\bprivate equity\b",
            r"\bstrategic investor\b",
            r"\bequity investment\b",
            r"\binvestment fund\b"
        ],

        "recipient_patterns": [
            r"\bseeking equity investment\b",
            r"\bfundraising\b",
            r"\brais\w* capital\b",
            r"\bstrategic investor\b",
            r"\bequity funding\b"
        ]
    },

    {
        "type": "Business Financing Partnership",

        "provider_patterns": [
            r"\bbusiness loans?\b",
            r"\bworking capital financing\b",
            r"\bdebt financing\b",
            r"\bcredit facilities\b",
            r"\bproject finance\b",
            r"\bbusiness financing\b",
            r"\blending services\b"
        ],

        "recipient_patterns": [
            r"\bseeking financing\b",
            r"\bworking capital\b",
            r"\bbusiness loans?\b",
            r"\bcredit facilities\b",
            r"\bdebt financing\b",
            r"\bfunding requirements\b"
        ]
    }

]


# =====================================
# 3. COMBINE COMPANY INFORMATION
# =====================================

def combine_fields(company, fields):

    return " ".join(

        str(company.get(field) or "")

        for field in fields

    )


# =====================================
# 4. EXTRACT MATCHING EVIDENCE
# =====================================

def extract_pattern_evidence(text, patterns):

    if not text:

        return []

    evidence = []

    for pattern in patterns:

        matches = re.finditer(
            pattern,
            text,
            re.IGNORECASE
        )

        for match in matches:

            start = max(0, match.start() - 65)

            end = min(
                len(text),
                match.end() + 85
            )

            snippet = text[start:end].strip()

            snippet = re.sub(
                r"\s+",
                " ",
                snippet
            )

            if snippet not in evidence:

                evidence.append(snippet)

            if len(evidence) >= 3:

                return evidence

    return evidence


# =====================================
# 5. CLASSIFY BUSINESS RELATIONSHIP
# =====================================

def classify_relationship(

    provider,

    recipient,

    semantic_matches=None,

    matched_concepts=None

):

    semantic_matches = semantic_matches or []

    matched_concepts = matched_concepts or []

    # Extract actual business information

    provider_text = combine_fields(

        provider,

        ["products", "capabilities"]

    )

    recipient_text = combine_fields(

        recipient,

        ["requirements"]

    )

    # Evaluate relationship rules

    for rule in RELATIONSHIP_RULES:

        provider_evidence = extract_pattern_evidence(

            provider_text,

            rule["provider_patterns"]

        )

        recipient_evidence = extract_pattern_evidence(

            recipient_text,

            rule["recipient_patterns"]

        )

        # Some relationships require explicit purchase intent.

        intent_patterns = rule.get(
            "recipient_intent_patterns"
        )

        if intent_patterns:

            intent_evidence = extract_pattern_evidence(

                recipient_text,

                intent_patterns

            )

        else:

            intent_evidence = ["Recipient requirements identified"]

        # Both sides must provide evidence.

        if (

            provider_evidence

            and recipient_evidence

            and intent_evidence

        ):

            relationship_type = rule["type"]

            return {

                "relationship_type": relationship_type,

                "evidence_level": "Strong",

                "classification_source": "Explicit document evidence",

                "classification_reason": (

                    f"{provider['company_name']} has recorded "

                    f"offerings relevant to {recipient['company_name']}'s "

                    "stated requirements."

                ),

                "provider_evidence": provider_evidence,

                "recipient_evidence": recipient_evidence,

                "is_rule_supported": True

            }

    # =================================
    # SEMANTIC-ONLY MATCH
    # =================================

    if semantic_matches or matched_concepts:

        return {

            "relationship_type": (

                "Potential Complementary-Capability Partnership"

            ),

            "evidence_level": "Tentative",

            "classification_source": "Keyword/semantic similarity only",

            "classification_reason": (

                "The companies show potentially related capabilities "

                "and requirements, but the exact commercial relationship "

                "could not be established from explicit document evidence."

            ),

            "provider_evidence": [],

            "recipient_evidence": [],

            "is_rule_supported": False

        }

    # =================================
    # NO RELATIONSHIP IDENTIFIED
    # =================================

    return {

        "relationship_type": "Unclassified",

        "evidence_level": "Insufficient",

        "classification_source": "No reliable match",

        "classification_reason": (

            "The available information does not establish "

            "a clear commercial relationship."

        ),

        "provider_evidence": [],

        "recipient_evidence": [],

        "is_rule_supported": False

    }


# =====================================
# 6. ANALYSE ONE BUSINESS DIRECTION
# =====================================

def analyse_direction(

    provider,

    recipient,

    concepts,

    semantic_matches=None,

    direction_score=None

):

    semantic_matches = semantic_matches or []

    # Classify actual relationship

    classification = classify_relationship(

        provider,

        recipient,

        semantic_matches,

        concepts

    )

    # Collect keyword-based evidence

    provider_text = combine_fields(

        provider,

        ["products", "capabilities"]

    )

    recipient_text = combine_fields(

        recipient,

        ["requirements"]

    )

    offering_evidence = extract_pattern_evidence(

        provider_text,

        [

            CONCEPT_PATTERNS[concept]

            for concept in concepts

            if concept in CONCEPT_PATTERNS

        ]

    )

    requirement_evidence = extract_pattern_evidence(

        recipient_text,

        [

            CONCEPT_PATTERNS[concept]

            for concept in concepts

            if concept in CONCEPT_PATTERNS

        ]

    )

    return {

        "provider": provider["company_name"],

        "recipient": recipient["company_name"],

        "direction_score": direction_score,

        "matched_concepts": concepts,

        "relationship_type": classification["relationship_type"],

        "opportunity": classification["relationship_type"],

        "evidence_level": classification["evidence_level"],

        "classification_source": classification["classification_source"],

        "classification_reason": classification["classification_reason"],

        "provider_classification_evidence": classification["provider_evidence"],

        "recipient_classification_evidence": classification["recipient_evidence"],

        "is_rule_supported": classification["is_rule_supported"],

        "summary": classification["classification_reason"],

        "offering_evidence": offering_evidence,

        "requirement_evidence": requirement_evidence,

        "semantic_matches": semantic_matches

    }


# =====================================
# 7. GENERATE COMPLETE OPPORTUNITY REPORT
# =====================================

def generate_opportunity_report(

    company_a,

    company_b,

    compatibility_result

):

    # =================================
    # DIRECTION 1
    #
    # B provides something A needs.
    # =================================

    a_to_b = analyse_direction(

        provider=company_b,

        recipient=company_a,

        concepts=compatibility_result.get(

            "a_to_b_matches",

            []

        ),

        semantic_matches=compatibility_result.get(

            "a_to_b_semantic_matches",

            []

        ),

        direction_score=compatibility_result.get(

            "a_to_b_score"

        )

    )

    # =================================
    # DIRECTION 2
    #
    # A provides something B needs.
    # =================================

    b_to_a = analyse_direction(

        provider=company_a,

        recipient=company_b,

        concepts=compatibility_result.get(

            "b_to_a_matches",

            []

        ),

        semantic_matches=compatibility_result.get(

            "b_to_a_semantic_matches",

            []

        ),

        direction_score=compatibility_result.get(

            "b_to_a_score"

        )

    )

    # =================================
    # 8. CLASSIFY OPPORTUNITIES
    # =================================

    directions = []

    secondary_overlaps = []

    for direction in [a_to_b, b_to_a]:

        has_evidence = (

            direction["evidence_level"] != "Insufficient"

        )

        score = direction["direction_score"]

        # A primary recommendation must have
        # explicit evidence from both companies.

        if (

            has_evidence

            and direction["is_rule_supported"]

            and score is not None

            and score >= MIN_DIRECTION_SCORE

        ):

            directions.append(direction)

        elif has_evidence:

            secondary_overlaps.append(direction)

    # Sort strongest directions first.

    directions.sort(

        key=lambda x: x["direction_score"],

        reverse=True

    )

    secondary_overlaps.sort(

        key=lambda x: (

            x["direction_score"]

            if x["direction_score"] is not None

            else -1

        ),

        reverse=True

    )

    # =================================
    # 9. IDENTIFY PRIMARY RELATIONSHIP
    # =================================

    if directions:

        primary_direction = directions[0]

        primary_relationship = (

            primary_direction["relationship_type"]

        )

        primary_direction_label = (

            f"{primary_direction['provider']} → "

            f"{primary_direction['recipient']}"

        )

    elif secondary_overlaps:

        primary_direction = secondary_overlaps[0]

        primary_relationship = (

            "Possible: "

            + primary_direction["relationship_type"]

        )

        primary_direction_label = (

            "Unqualified candidate: "

            + primary_direction["provider"]

            + " → "

            + primary_direction["recipient"]

        )

    else:

        primary_relationship = "No qualified relationship"

        primary_direction_label = "No qualified direction"


    # =================================
    # 10. GENERATE OVERALL SUMMARY
    # =================================

    if len(directions) == 2:

        overall_summary = (

            f"{company_a['company_name']} and "

            f"{company_b['company_name']} demonstrate "

            "potential for mutually beneficial business collaboration. "

            "Both directions have explicit supporting evidence."

        )

    elif len(directions) == 1:

        direction = directions[0]

        overall_summary = (

            f"A potential business opportunity exists where "

            f"{direction['provider']} could provide products "

            f"or capabilities to {direction['recipient']}. "

            "The relationship is primarily directional."

        )

    elif secondary_overlaps:

        overall_summary = (

            "Potential relationships were identified, but the available "

            "evidence is not sufficient for a qualified recommendation. "

            "Further verification is required."

        )

    else:

        overall_summary = (

            "No sufficiently supported commercial relationship "

            "was identified between these companies."

        )

    # =================================
    # 11. RETURN REPORT
    # =================================

    return {

        "company_a": company_a["company_name"],

        "company_b": company_b["company_name"],

        "overall_summary": overall_summary,

        "directions": directions,

        "secondary_overlaps": secondary_overlaps,

        "primary_relationship": primary_relationship,

        "primary_direction_label": primary_direction_label,

        "compatibility_score": compatibility_result.get(

            "overall_score"

        ),

        "relationship": primary_relationship,

        "recommendation": compatibility_result.get(

            "recommendation"

        )

    }