import json
import pandas as pd
from datetime import datetime, timezone

from data_collection.weather_collector import get_weather
from data_collection.nasa_firms_collector import collect_satellite_data
from data_collection.simulation_collector import collect_simulation_data
from data_fusion.reliability_engine import calculate_reliability


# Chennai demonstration coordinates
LATITUDE = 13.0827
LONGITUDE = 80.2707


def integrate_all_data():

    print("\nAI DEFENCE SYSTEM - DATA INTEGRATION")
    print("=" * 45)

    # 1. Collect live weather data
    print("\n[1] Collecting Open-Meteo weather data...")
    weather_data = get_weather(LATITUDE, LONGITUDE)

    weather_result = calculate_reliability(
        source_name="Open-Meteo",
        data=weather_data,
        required_fields=[
            "temperature_c",
            "humidity_percent",
            "wind_speed_kmh"
        ],
        observation_time=weather_data.get("observation_time"),
        retrieval_success=weather_data.get("data_status") == "success"
    )

    # 2. Collect NASA satellite data
    print("\n[2] Collecting NASA FIRMS satellite data...")
    nasa_data = collect_satellite_data()

    nasa_result = calculate_reliability(
        source_name="NASA FIRMS",
        data=nasa_data,
        required_fields=[
            "latitude",
            "longitude",
            "acq_date",
            "confidence",
            "frp"
        ],
        retrieval_success=nasa_data is not None
    )

    # 3. Generate simulated soldier and drone data
    print("\n[3] Generating simulated soldier and drone data...")
    simulation_data = collect_simulation_data()

    soldier_data = simulation_data["soldier_data"]
    drone_data = simulation_data["drone_data"]

    soldier_result = calculate_reliability(
        source_name="Simulated Soldier",
        data=soldier_data,
        required_fields=[
            "latitude",
            "longitude",
            "activity",
            "battery_percent",
            "timestamp"
        ],
        observation_time=soldier_data["timestamp"]
    )

    drone_result = calculate_reliability(
        source_name="Simulated Drone",
        data=drone_data,
        required_fields=[
            "altitude_m",
            "speed_kmh",
            "battery_percent",
            "status",
            "timestamp"
        ],
        observation_time=drone_data["timestamp"]
    )

    # 4. Prepare satellite records
    nasa_records = (
        nasa_data.to_dict(orient="records")
        if isinstance(nasa_data, pd.DataFrame)
        else []
    )

    # 5. Combine all collected data
    integrated_data = {
        "system": "AI Defence Surveillance and Soldier Assistance System",
        "generated_at": datetime.now(timezone.utc).isoformat(),

        "data_sources": {
            "weather": weather_data,
            "nasa_satellite": nasa_records,
            "soldier_simulation": soldier_data,
            "drone_simulation": drone_data
        },

        "reliability_reports": [
            weather_result,
            nasa_result,
            soldier_result,
            drone_result
        ]
    }

    # 6. Save integrated output
    output_file = "data_fusion/fused_data.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(integrated_data, file, indent=4, default=str)

    # 7. Display reliability summary
    print("\nINTEGRATION SUMMARY")
    print("=" * 45)

    for report in integrated_data["reliability_reports"]:
        print(
            f"{report['source']}: "
            f"{report['reliability_score']}/100 - "
            f"{report['status']}"
        )

    print("\nIntegrated data saved to:", output_file)

    return integrated_data


if __name__ == "__main__":
    integrate_all_data()
