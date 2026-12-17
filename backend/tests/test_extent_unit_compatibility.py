import pytest
from typing import get_args

from app.schemas.property import ExtentUnit
from app.verification.normalizer import convert_to_square_yards
from app.verification.valuation_engine import estimate_property_value


@pytest.mark.parametrize("unit,extent,expected", [
    ("square_yards", 100, 100),
    ("square_feet", 900, 100),
    ("square_metres", 100, 119.599004630108),
    ("acres", 1, 4840),
    ("cents", 1, 48.4),
    ("hectares", 1, 11959.9004630108),
])
def test_api_unit_conversion(unit, extent, expected):
    assert float(convert_to_square_yards(
        extent, unit
    )) == pytest.approx(expected)


@pytest.mark.parametrize("unit", get_args(ExtentUnit))
def test_api_unit_valuation(unit):
    result = estimate_property_value(
        extent=100,
        extent_unit=unit,
        asking_price=500000,
    )

    assert result["area_sq_yards"] > 0
    assert result["asking_rate_per_sq_yard"] > 0
    assert result["estimated_market_value"] is None


def test_unsupported_unit_rejected():
    with pytest.raises(ValueError):
        convert_to_square_yards(100, "unknown_unit")
