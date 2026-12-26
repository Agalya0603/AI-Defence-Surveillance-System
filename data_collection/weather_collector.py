import requests
from datetime import datetime, timezone


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def get_weather(latitude: float, longitude: float):
    """
    Fetch current weather observations from Open-Meteo.
    """

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
            "wind_direction_10m"
        ],
        "timezone": "UTC"
    }

    try:
        response = requests.get(
            OPEN_METEO_URL,
            params=params,
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        current = data.get("current", {})

        return {
            "source": "Open-Meteo",
            "latitude": latitude,
            "longitude": longitude,
            "observation_time": current.get("time"),
            "temperature_c": current.get("temperature_2m"),
            "humidity_percent": current.get("relative_humidity_2m"),
            "precipitation_mm": current.get("precipitation"),
            "wind_speed_kmh": current.get("wind_speed_10m"),
            "wind_direction_degrees": current.get("wind_direction_10m"),
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "data_status": "success"
        }

    except requests.RequestException as error:
        return {
            "source": "Open-Meteo",
            "data_status": "failed",
            "error": str(error)
        }


if __name__ == "__main__":
    # Test coordinates: Chennai, India
    weather_data = get_weather(13.0827, 80.2707)

    print("OPEN-METEO WEATHER DATA")
    print("----------------------")

    for key, value in weather_data.items():
        print(f"{key}: {value}")
