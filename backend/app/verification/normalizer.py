"""Deterministic property value normalization utilities."""

import re
from decimal import Decimal, InvalidOperation


def _clean(value):
    """Return trimmed, whitespace-normalized text or None."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return re.sub(r"\s+", " ", text)


def normalize_name(value):
    """Normalize names for comparison without modifying the original."""
    text = _clean(value)
    return text.casefold() if text else None


def normalize_location(value):
    """Normalize location names for case-insensitive comparison."""
    text = _clean(value)
    return text.casefold() if text else None


def _normalize_reference(value):
    """Normalize reference spacing while preserving / and -."""
    text = _clean(value)
    if not text:
        return None

    text = re.sub(r"\s*([/-])\s*", r"\1", text)
    return text.casefold()


def normalize_survey_number(value):
    """Normalize survey numbers without merging subdivisions."""
    return _normalize_reference(value)


def normalize_registration_number(value):
    """Normalize registration references while preserving separators."""
    return _normalize_reference(value)


# Conversion factors to square yards.
# Decimal arithmetic avoids binary floating-point conversion errors.
_UNIT_FACTORS = {
    "square yard": Decimal("1"),
    "square yards": Decimal("1"),
    "sq yard": Decimal("1"),
    "sq yards": Decimal("1"),
    "sq yd": Decimal("1"),
    "sq yds": Decimal("1"),
    "yd2": Decimal("1"),

    "square foot": Decimal("1") / Decimal("9"),
    "square feet": Decimal("1") / Decimal("9"),
    "sq foot": Decimal("1") / Decimal("9"),
    "sq feet": Decimal("1") / Decimal("9"),
    "sq ft": Decimal("1") / Decimal("9"),
    "sq ft.": Decimal("1") / Decimal("9"),
    "ft2": Decimal("1") / Decimal("9"),

    "square metre": Decimal("1.195990046301080"),
    "square metres": Decimal("1.195990046301080"),
    "square meter": Decimal("1.195990046301080"),
    "square meters": Decimal("1.195990046301080"),
    "sq metre": Decimal("1.195990046301080"),
    "sq meter": Decimal("1.195990046301080"),
    "sq m": Decimal("1.195990046301080"),
    "m2": Decimal("1.195990046301080"),

    "acre": Decimal("4840"),
    "acres": Decimal("4840"),
    "ac": Decimal("4840"),

    "cent": Decimal("48.4"),
    "cents": Decimal("48.4"),

    "hectare": Decimal("11959.9004630108"),
    "hectares": Decimal("11959.9004630108"),
    "ha": Decimal("11959.9004630108"),
}


def convert_to_square_yards(value, unit):
    """
    Convert an area to square yards.

    Returns:
        Decimal: Converted area.
        None: Missing value or missing unit.

    Raises:
        ValueError: Invalid area or unsupported/ambiguous unit.
    """
    if value is None or (isinstance(value, str) and not value.strip()):
        return None

    if unit is None or not str(unit).strip():
        raise ValueError("Area unit is required.")

    if isinstance(value, bool):
        raise ValueError("Boolean values are not valid land areas.")

    try:
        amount = Decimal(str(value).strip().replace(",", ""))
    except (InvalidOperation, ValueError):
        raise ValueError("Invalid land area value.") from None

    if not amount.is_finite() or amount < 0:
        raise ValueError("Land area must be a finite, non-negative number.")

    unit_key = re.sub(r"\s+", " ", str(unit).strip().casefold().replace("_", " "))

    factor = _UNIT_FACTORS.get(unit_key)
    if factor is None:
        raise ValueError(f"Unsupported or ambiguous area unit: {unit}")

    return amount * factor
