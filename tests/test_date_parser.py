from datetime import date
from tools.weather_tool import _parse_date


def test_iso_date():
    assert _parse_date("2025-08-05") == date(2025, 8, 5)
