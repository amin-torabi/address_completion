import os

import requests
from dotenv import load_dotenv

load_dotenv()
GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
INPUT_TEXT_MIN_LENGTH = 3


def get_place_suggestions(
    input_text: str,
    country_code: str | None = None,
) -> list[dict]:
    """Fetch suggestions from Google Places API."""
    if not input_text or len(input_text) < INPUT_TEXT_MIN_LENGTH:
        return []

    url = "https://maps.googleapis.com/maps/api/place/autocomplete/json"
    params = {"input": input_text, "key": GOOGLE_PLACES_API_KEY, "types": "address"}

    # Add country restriction if provided
    if country_code:
        params["components"] = f"country:{country_code}"

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Request error: {e}")
        return []
    else:
        if data.get("status") == "OK":
            predictions = data.get("predictions", [])

            # If "Others" is selected (empty country_code), filter out the 5 main countries
            if country_code == "":
                excluded_countries = [
                    "United States",
                    "Canada",
                    "Australia",
                    "New Zealand",
                    "UK",
                ]
                suggestions = []

                for prediction in predictions:
                    description = prediction["description"]
                    # Check if any excluded country is in the description
                    is_excluded = any(
                        country in description for country in excluded_countries
                    )

                    if not is_excluded:
                        suggestions.append(
                            {
                                "description": description,
                                "place_id": prediction["place_id"],
                            },
                        )
                return suggestions

            # Normal case - return all suggestions for the selected country
            suggestions = []
            for prediction in predictions:
                suggestions.append(
                    {
                        "description": prediction["description"],
                        "place_id": prediction["place_id"],
                    },
                )
            return suggestions
        print(f"API Error: {data.get('status')}")
        return []


def get_place_details(place_id: str) -> dict | None:
    """Fetch detailed information including postal code and validation status for a specific place."""
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        "place_id": place_id,
        "key": GOOGLE_PLACES_API_KEY,
        "fields": "address_components,formatted_address,types",
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Place Details request error: {e}")
        return None
    else:
        if data.get("status") == "OK":
            result = data.get("result", {})
            address_components = result.get("address_components", [])

            # Extract postal code, street number, and route from address components
            postal_code = None
            street_number = None
            route = None

            for component in address_components:
                types = component.get("types", [])
                if "postal_code" in types:
                    postal_code = component.get("long_name")
                if "street_number" in types:
                    street_number = component.get("long_name")
                if "route" in types:
                    route = component.get("long_name")

            # Determine validation status
            validation_status = determine_validation_status(street_number, route)

            return {
                "formatted_address": result.get("formatted_address"),
                "postal_code": postal_code,
                "validation_status": validation_status,
            }
        print(f"Place Details API Error: {data.get('status')}")
        return None


def determine_validation_status(
    street_number: str | None,
    route: str | None,
) -> dict[str, str]:
    """
    Determine validation status based on address completeness.

    Returns: dict with status ("verified" or "partial") and icon
    """
    # Simple rule: if both street_number and route exist, it's verified
    if street_number and route:
        return {"status": "verified", "icon": "✅"}
    return {"status": "partial", "icon": "⚠️"}
