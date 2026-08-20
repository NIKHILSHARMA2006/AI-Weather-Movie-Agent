import json
from datetime import date, datetime, timedelta
from typing import Optional

import dateparser
import requests
from langchain.tools import tool

from config import (
    OPEN_METEO_ARCHIVE_URL,
    OPEN_METEO_FORECAST_URL,
    OPEN_METEO_GEOCODING_URL,
    REQUEST_TIMEOUT,
)

WEATHER_CODE = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _parse_date(date_text: Optional[str]) -> date:
    if not date_text or not date_text.strip():
        return datetime.now().date()

    parsed = dateparser.parse(
        date_text,
        settings={
            "PREFER_DATES_FROM": "current_period",
            "RETURN_AS_TIMEZONE_AWARE": False,
        },
    )
    if not parsed:
        raise ValueError(f"Could not understand the requested date: {date_text}")
    return parsed.date()


def _geocode(city: str) -> dict:
    response = requests.get(
        OPEN_METEO_GEOCODING_URL,
        params={
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json",
        },
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    results = payload.get("results") or []
    if not results:
        raise ValueError(f"Location not found: {city}")

    item = results[0]
    return {
        "name": item.get("name", city),
        "country": item.get("country", ""),
        "admin1": item.get("admin1", ""),
        "latitude": item["latitude"],
        "longitude": item["longitude"],
        "timezone": item.get("timezone", "auto"),
    }


def _fetch_day(city: str, requested_date: date) -> dict:
    location = _geocode(city)
    today = datetime.now().date()

    # Open-Meteo Forecast API supports current forecasts and recent past data.
    # For older dates, use the Historical Weather API (archive endpoint).
    if requested_date >= today - timedelta(days=92) and requested_date <= today + timedelta(days=16):
        url = OPEN_METEO_FORECAST_URL
        params = {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "start_date": requested_date.isoformat(),
            "end_date": requested_date.isoformat(),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "apparent_temperature_max,apparent_temperature_min,"
                "precipitation_sum,wind_speed_10m_max"
            ),
            "hourly": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation_probability,precipitation,weather_code,"
                "wind_speed_10m,pressure_msl"
            ),
            "timezone": "auto",
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
        }
    elif requested_date < today - timedelta(days=92):
        url = OPEN_METEO_ARCHIVE_URL
        params = {
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "start_date": requested_date.isoformat(),
            "end_date": requested_date.isoformat(),
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "apparent_temperature_max,apparent_temperature_min,"
                "precipitation_sum,wind_speed_10m_max"
            ),
            "hourly": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "precipitation,weather_code,wind_speed_10m,pressure_msl"
            ),
            "timezone": "auto",
            "temperature_unit": "celsius",
            "wind_speed_unit": "kmh",
        }
    else:
        raise ValueError(
            "That future date is outside Open-Meteo's currently available forecast horizon "
            "(up to 16 days). Please choose a nearer date."
        )

    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
    response.raise_for_status()
    data = response.json()

    daily = data.get("daily", {})
    if not daily.get("time"):
        raise ValueError("Open-Meteo returned no daily weather data for that date.")

    weather_code = daily.get("weather_code", [None])[0]
    return {
        "kind": "weather",
        "location": location["name"],
        "country": location["country"],
        "state": location["admin1"],
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "timezone": data.get("timezone", location["timezone"]),
        "date": requested_date.isoformat(),
        "date_label": requested_date.strftime("%A, %d %B %Y"),
        "weather_code": weather_code,
        "condition": WEATHER_CODE.get(weather_code, "Weather data available"),
        "temperature_max": (daily.get("temperature_2m_max") or [None])[0],
        "temperature_min": (daily.get("temperature_2m_min") or [None])[0],
        "apparent_max": (daily.get("apparent_temperature_max") or [None])[0],
        "apparent_min": (daily.get("apparent_temperature_min") or [None])[0],
        "precipitation": (daily.get("precipitation_sum") or [None])[0],
        "wind_max": (daily.get("wind_speed_10m_max") or [None])[0],
        "source": "Open-Meteo",
    }


@tool
def get_weather(city: str, date_text: str = "") -> str:
    """Fetch weather for a city and requested date.

    city: one city/location name.
    date_text: optional natural-language date such as 'today', 'tomorrow',
    'yesterday', '15 August 2026', or '2025-08-05'. If omitted, use today.
    Call this tool once for each requested weather location.
    """
    try:
        requested_date = _parse_date(date_text)
        result = _fetch_day(city, requested_date)
        return json.dumps(result, ensure_ascii=False)
    except requests.RequestException as exc:
        return json.dumps({
            "kind": "weather",
            "error": "Unable to reach Open-Meteo right now.",
            "details": str(exc),
            "location": city,
        }, ensure_ascii=False)
    except Exception as exc:
        return json.dumps({
            "kind": "weather",
            "error": str(exc),
            "location": city,
        }, ensure_ascii=False)
