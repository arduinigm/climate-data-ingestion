"""Extraction step of the climate data pipeline.
 
Fetches geocoding information for a target city and then retrieves the
corresponding historical daily weather data from the Open-Meteo API.
"""

from typing import Optional, Tuple

import requests
import pandas as pd
from loguru import logger

from src.config import load_config

def get_coordinates(location: str, url: str) -> list[dict]:
    """Fetch candidate geographic coordinates for a location name.
 
    Args:
        location: City or place name to search for.
        url: Base URL of the geocoding endpoint.
        timeout: Maximum time, in seconds, to wait for the response.
 
    Returns:
        A list of matching location records. Each record is a dictionary
        with keys such as ``name``, ``country``, ``latitude`` and
        ``longitude``. Returns an empty list when there are no matches.
 
    Raises:
        requests.HTTPError: If the geocoding request returns an error status.
        requests.RequestException: For network-level failures (timeout, DNS, etc.).
    """
    response = requests.get(url, params={"name":location})
    return response.json().get('results', [])

def select_location(results: list[dict]) -> dict:
    """Select a single location from a list of geocoding candidates.
 
    If exactly one candidate is found it is returned automatically. When
    several candidates exist, the user is prompted to choose one
    interactively.
 
    Args:
        results: List of location records returned by :func:`get_coordinates`.
 
    Returns:
        The selected location record.
 
    Raises:
        ValueError: If ``results`` is empty (no locations found).
    """
    if len(results) == 0:
        raise ValueError("No locations found.")

    elif len(results) == 1:
        logger.info(f"Unique location found: {results[0]['name']}")
        return results[0]
    
    else:
        logger.info(f"Multiple locations found: ")
        for i, location in enumerate(results):
            print(f"{i}: {location['name']}, {location['country']} - ({location['latitude']}, {location['longitude']})")
    
        while True:
            try:
                option = int(input(f"\nSelect a location (0-{len(results)-1}): "))
                if 0 <= option < len(results):
                    return results[option]
                else:
                    print(f"Please type a number between 0 and {len(results)-1}")
            except ValueError:
                print("Please type a valid number")

def extract_weather_data(config: dict) -> Tuple[Optional[pd.DataFrame], Optional[dict]]:
    """Extract historical daily weather data for the configured city.
 
    Resolves the target city into coordinates, then requests the daily
    weather variables defined in the configuration from the weather endpoint.
 
    Args:
        config: Parsed configuration dictionary. Expected keys include
            ``endpoints``, ``geocoding``, ``weather_api`` and ``request``.
 
    Returns:
        A tuple ``(df, location)`` where ``df`` is a DataFrame with the raw
        daily weather data and ``location`` is the selected location record.
        Both elements are ``None`` if the weather request fails.
 
    Raises:
        ValueError: If no location matches the configured city.
        requests.RequestException: For network-level failures during geocoding.
    """
    timeout = config["request"]["timeout"]
    geo_url = config['endpoints']['geocoding']
    city = config['geocoding']['city']
    results = get_coordinates(city, geo_url)
    selected = select_location(results)

    weather_url = config['endpoints']['weather']
    params = {
        "latitude": selected['latitude'],
        "longitude": selected['longitude'],
        "start_date": config['weather_api']['start_date'],
        "end_date": config['weather_api']['end_date'],
        "daily": config['weather_api']['daily_variables'],
        "timezone": config['weather_api']['timezone'],
    }

    logger.info(f"Fetching weather data for {selected['name']}...")
    response = requests.get(weather_url, params=params, timeout=timeout)
    
    if response.status_code == 200:
        df = pd.DataFrame(response.json().get("daily", {}))
        logger.success("Data extracted successfully!")
        return df, selected
    
    else:
        logger.error(f"Request failed: {response.status_code} - {response.text}")
        return None, None