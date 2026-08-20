import json
from unittest.mock import Mock, patch

from tools.weather_tool import _fetch_day
from datetime import date


@patch("tools.weather_tool._geocode")
@patch("tools.weather_tool.requests.get")
def test_fetch_day_uses_forecast_for_near_date(mock_get, mock_geocode):
    mock_geocode.return_value = {
        "name": "Chennai",
        "country": "India",
        "admin1": "Tamil Nadu",
        "latitude": 13.08,
        "longitude": 80.27,
        "timezone": "Asia/Kolkata",
    }
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {
        "timezone": "Asia/Kolkata",
        "daily": {
            "time": ["2026-08-10"],
            "weather_code": [1],
            "temperature_2m_max": [31],
            "temperature_2m_min": [25],
            "apparent_temperature_max": [34],
            "apparent_temperature_min": [26],
            "precipitation_sum": [0],
            "wind_speed_10m_max": [18],
        },
    }
    mock_get.return_value = response

    result = _fetch_day("Chennai", date.today())
    assert result["kind"] == "weather"
    assert result["location"] == "Chennai"
