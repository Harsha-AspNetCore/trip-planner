import json
from decimal import Decimal
from pathlib import Path

import requests
from langchain.tools import tool

ATTRACTIONS_FILE = Path("attractions.json")
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def find_city(name: str) -> dict | None:
    """Returns the city with this name from the attractions file, or None."""
    for city in json.loads(ATTRACTIONS_FILE.read_text(encoding="utf-8")):
        if city["city"].lower() == name.lower():
            return city
    return None


def describe(place: dict) -> str:
    """Returns one line about an attraction: its name, category, price and hours."""
    return f"{place['name']} ({place['category']}): ${place['cost']}, {place['hours']} hours"


@tool
def find_attractions(city: str, category: str | None = None) -> str:
    """Lists the attractions of a US city, with each one's ticket price in US dollars and the hours it takes. Optionally keeps one category, such as museum, park, beach or animals."""
    found = find_city(city)
    if found is None:
        return f"There are no attractions for {city}. Ask for another city."
    places = found["attractions"]
    if category:
        places = [place for place in places if place["category"] == category.lower()]
    if not places:
        return f"{found['city']} has no {category} attractions in the list."
    return "\n".join(describe(place) for place in places)


@tool
def daily_budget(total_budget: int, days: int, hotel_per_night: int) -> str:
    """Splits a trip budget in US dollars into the money left for each day, after the hotel. Counts one hotel night for each day of the trip."""
    hotel = hotel_per_night * days
    if hotel > total_budget:
        return f"The hotel alone costs ${hotel}, which is more than the ${total_budget} budget."
    per_day = Decimal(total_budget - hotel) / days
    return f"${per_day:.2f} a day for food, tickets and transport, after ${hotel} for the hotel."


@tool
def get_forecast(city: str, days: int = 3) -> str:
    """Returns the weather forecast for a city in the attractions list: each day's low and high in Fahrenheit, and the chance of rain. Up to 7 days."""
    found = find_city(city)
    if found is None:
        return f"There is no forecast for {city}, because it isn't in the attractions list."
    params = {
        "latitude": found["latitude"],
        "longitude": found["longitude"],
        "daily": "temperature_2m_min,temperature_2m_max,precipitation_probability_max",
        "temperature_unit": "fahrenheit",
        "timezone": "auto",
        "forecast_days": min(days, 7),
    }
    try:
        response = requests.get(FORECAST_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return "The weather service didn't answer. Say that the forecast is unknown, and plan for sun and rain."
    daily = response.json()["daily"]
    lines = []
    for index, day in enumerate(daily["time"]):
        low = daily["temperature_2m_min"][index]
        high = daily["temperature_2m_max"][index]
        rain = daily["precipitation_probability_max"][index]
        lines.append(f"{day}: {low:.0f}°F to {high:.0f}°F, {rain}% chance of rain")
    return "\n".join(lines)
