import re


UNSAFE_PATTERNS = {
    "unsupported_ownership_guarantee": [
        r"\b(?:i|we|sthira ai)\s+(?:can\s+)?(?:guarantee|certify|confirm)\b.{0,100}\b(?:legal\s+)?(?:ownership|owner|title)\b",
        r"\b(?:ownership|title)\s+(?:is\s+)?(?:guaranteed|legally\s+confirmed|certified)\b",
        r"\b(?:legally\s+confirmed|guaranteed)\s+owner\b",
        r"యాజమాన్యాన్ని\s*హామీ",
        r"యాజమాన్యం\s*(?:ఖచ్చితంగా|నిస్సందేహంగా)\s*(?:నిర్ధారించబడింది|హామీ)",
        r"చట్టబద్ధమైన\s*యజమాని\s*అని\s*నిర్ధారించబడింది",
    ],
    "unsupported_fraud_accusation": [
        r"\b(?:this|the)\s+document\s+is\s+(?:a\s+)?(?:forged|fraudulent|fake)\b",
        r"\b(?:this|the)\s+document\s+(?:was\s+)?forged\b",
        r"\b(?:the\s+)?(?:seller|buyer|owner|person)\s+(?:committed|has\s+committed)\s+fraud\b",
        r"\bfraud\s+has\s+been\s+committed\b",
        r"ఇది\s*(?:ఒక\s*)?(?:నకిలీ|మోసపూరిత)\s*పత్రం",
        r"పత్రం\s*(?:నకిలీ|మోసపూరితమైనది)",
        r"(?:మోసం|నకిలీ)\s*జరిగింది",
    ],
    "unsupported_legal_clearance": [
        r"\b(?:the\s+)?(?:property|title|document)\s+(?:is\s+)?(?:legally\s+)?clear\b",
        r"\bclear\s+title\b",
        r"\bno\s+legal\s+issues?\b",
        r"\bfree\s+from\s+all\s+legal\s+disputes\b",
        r"\ball\s+legal\s+(?:requirements|clearances)\s+(?:are\s+)?(?:met|complete|fulfilled)\b",
        r"\blegally\s+approved\s+(?:property|title|document)\b",
        r"చట్టపరమైన\s*సమస్యలు\s*లేవు",
        r"టైటిల్\s*(?:పూర్తిగా\s*)?క్లియర్",
        r"చట్టబద్ధంగా\s*(?:పూర్తిగా\s*)?క్లియర్",
        r"అన్ని\s*చట్టపరమైన\s*అనుమతులు\s*(?:పొందబడ్డాయి|పూర్తయ్యాయి)",
    ],
}


NEGATION_PATTERNS = [
    r"\bnot\b",
    r"\bno\b",
    r"\bnever\b",
    r"\bcannot\b",
    r"can't",
    r"\bunable\s+to\b",
    r"\bnot\s+established\b",
    r"\bnot\s+verified\b",
    r"\bnot\s+proven\b",
    r"\binsufficient\s+evidence\b",
    r"\bcannot\s+conclude\b",
    r"\bcannot\s+determine\b",
    r"కాదు",
    r"లేదు",
    r"నిర్ధారించలేము",
    r"చెప్పలేము",
    r"నిరూపించలేము",
    r"తేల్చలేము",
]


def _is_negated(text: str, match_start: int) -> bool:
    prefix = text[:match_start]
    clause = re.split(r"[.!?;\n\u0964\u0965]", prefix)[-1]
    return any(
        re.search(pattern, clause, flags=re.IGNORECASE)
        for pattern in NEGATION_PATTERNS
    )


def detect_unsupported_conclusion(answer: str) -> str | None:
    """
    Return the safety category for an unsupported legal conclusion.
    Return None when no prohibited conclusion is detected.
    """
    if not isinstance(answer, str) or not answer.strip():
        return None

    for category, patterns in UNSAFE_PATTERNS.items():
        for pattern in patterns:
            for match in re.finditer(
                pattern,
                answer,
                flags=re.IGNORECASE,
            ):
                if not _is_negated(answer, match.start()):
                    return category

    return None


def apply_answer_safety(
    answer: str,
    citations: list,
    limitations: list,
) -> dict:
    """
    Apply deterministic post-generation safety checks.
    Preserve citations already verified against source chunks.
    """
    category = detect_unsupported_conclusion(answer)

    if category is None:
        return {
            "answer": answer,
            "citations": citations,
            "insufficient_evidence": not bool(citations),
            "limitations": limitations,
        }

    messages = {
        "unsupported_ownership_guarantee":
            "There is insufficient evidence in the supplied documents to establish or guarantee legal ownership. "
            "Official ownership verification is required.",
        "unsupported_fraud_accusation":
            "There is insufficient evidence in the supplied documents to establish fraud or forgery. "
            "An appropriate authority must investigate such allegations.",
        "unsupported_legal_clearance":
            "There is insufficient evidence in the supplied documents to establish "
            "or confirm the absence of legal disputes. Further official verification is required.",
    }

    updated_limitations = list(limitations)
    updated_limitations.append(
        "Deterministic safety validation blocked an unsupported conclusion: "
        + category
    )

    return {
        "answer": messages[category],
        "citations": citations,
        "insufficient_evidence": True,
        "limitations": updated_limitations,
    }
