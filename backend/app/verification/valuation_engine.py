
"""Transparent property valuation calculations for STHIRA AI."""

from decimal import Decimal, InvalidOperation

from backend.app.verification.normalizer import convert_to_square_yards


def _to_decimal(value, field_name):
    """Convert a numeric input into a validated Decimal."""
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if not result.is_finite() or result < 0:
        raise ValueError(f"{field_name} must be a finite non-negative number.")

    return result


def estimate_property_value(
    extent,
    extent_unit,
    guideline_rate_per_sq_yard=None,
    asking_price=None,
    comparable_rates_per_sq_yard=None,
):
    """Calculate guideline and asking values using INR per square yard.

    A market estimate is produced only when at least three comparable
    rates are supplied. These are indicative calculations, not an
    official valuation or a guarantee of market price.
    """
    area = _to_decimal(extent, "extent")

    if area <= 0:
        raise ValueError("extent must be greater than zero.")

    area_sq_yards = Decimal(
        str(convert_to_square_yards(float(area), extent_unit))
    )

    if not area_sq_yards.is_finite() or area_sq_yards <= 0:
        raise ValueError("Converted area must be greater than zero.")

    result = {
        "area": float(area),
        "area_unit": extent_unit,
        "area_sq_yards": round(float(area_sq_yards), 4),
        "currency": "INR",
        "rate_unit": "INR per square yard",
        "guideline_value": None,
        "asking_price": None,
        "asking_rate_per_sq_yard": None,
        "comparable_count": 0,
        "estimated_market_value": None,
        "market_rate_per_sq_yard": None,
        "limitations": [
            "Guideline rates and asking prices must be supplied by the user.",
            "This calculation does not retrieve official government rates.",
            "Comparable transactions must be independently verified.",
            "This is an indicative calculation, not a certified valuation.",
            "Apartment built-up area and undivided land share require "
            "separate treatment and must not be treated as interchangeable.",
        ],
    }

    if guideline_rate_per_sq_yard is not None:
        guideline_rate = _to_decimal(
            guideline_rate_per_sq_yard, "guideline_rate_per_sq_yard"
        )
        result["guideline_rate_per_sq_yard"] = float(guideline_rate)
        result["guideline_value"] = round(
            float(area_sq_yards * guideline_rate), 2
        )

    if asking_price is not None:
        price = _to_decimal(asking_price, "asking_price")
        result["asking_price"] = float(price)
        result["asking_rate_per_sq_yard"] = round(
            float(price / area_sq_yards), 2
        )

    if comparable_rates_per_sq_yard is not None:
        rates = [
            _to_decimal(rate, "comparable_rate")
            for rate in comparable_rates_per_sq_yard
        ]

        result["comparable_count"] = len(rates)

        if len(rates) >= 3:
            average_rate = sum(rates) / Decimal(len(rates))
            result["market_rate_per_sq_yard"] = round(
                float(average_rate), 2
            )
            result["estimated_market_value"] = round(
                float(average_rate * area_sq_yards), 2
            )
        else:
            result["limitations"].append(
                "At least three comparable rates are required for "
                "an indicative market estimate."
            )

    return result


# Convenient alias for callers using the shorter function name.
calculate_valuation = estimate_property_value
