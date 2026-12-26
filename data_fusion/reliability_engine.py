from datetime import datetime, timezone
import pandas as pd


def calculate_reliability(
    source_name,
    data,
    required_fields=None,
    observation_time=None,
    max_age_minutes=180,
    retrieval_success=True
):
    """
    Calculate data quality reliability (0-100).
    No observations means reliability cannot be assessed.
    """

    required_fields = required_fields or []
    score = 100
    issues = []

    if not retrieval_success or data is None:
        return {
            "source": source_name,
            "reliability_score": 0,
            "status": "FAILED",
            "record_count": 0,
            "observation_available": False,
            "issues": ["Data collection failed or unavailable"]
        }

    if isinstance(data, pd.DataFrame):
        available_fields = list(data.columns)
        record_count = len(data)

    elif isinstance(data, dict):
        available_fields = list(data.keys())
        record_count = 1

    elif isinstance(data, list):
        available_fields = (
            list(data[0].keys())
            if data and isinstance(data[0], dict)
            else []
        )
        record_count = len(data)

    else:
        available_fields = []
        record_count = 0

    # No observations: quality cannot be assessed.
    if record_count == 0:
        return {
            "source": source_name,
            "reliability_score": None,
            "status": "NO_OBSERVATIONS",
            "record_count": 0,
            "observation_available": False,
            "issues": ["No observations returned; reliability cannot be assessed"]
        }

    missing_fields = [
        field for field in required_fields
        if field not in available_fields
    ]

    if missing_fields:
        score -= min(len(missing_fields) * 15, 45)
        issues.append(f"Missing fields: {missing_fields}")

    if observation_time:
        try:
            observed_at = datetime.fromisoformat(
                str(observation_time).replace("Z", "+00:00")
            )

            if observed_at.tzinfo is None:
                observed_at = observed_at.replace(
                    tzinfo=timezone.utc
                )

            age_minutes = (
                datetime.now(timezone.utc) - observed_at
            ).total_seconds() / 60

            if age_minutes > max_age_minutes:
                score -= 30
                issues.append("Observation is outdated")

            elif age_minutes < -5:
                score -= 20
                issues.append("Observation timestamp is in the future")

        except (ValueError, TypeError):
            score -= 15
            issues.append("Invalid observation timestamp")

    score = max(0, min(100, score))

    if score >= 80:
        status = "RELIABLE"
    elif score >= 50:
        status = "MODERATE"
    else:
        status = "LOW"

    return {
        "source": source_name,
        "reliability_score": score,
        "status": status,
        "record_count": record_count,
        "observation_available": True,
        "issues": issues
    }


if __name__ == "__main__":

    weather_data = {
        "temperature_c": 26,
        "humidity_percent": 65,
        "wind_speed_kmh": 12,
        "observation_time": datetime.now(
            timezone.utc
        ).isoformat()
    }

    weather_result = calculate_reliability(
        source_name="Open-Meteo",
        data=weather_data,
        required_fields=[
            "temperature_c",
            "humidity_percent",
            "wind_speed_kmh"
        ],
        observation_time=weather_data["observation_time"]
    )

    nasa_data = pd.read_csv(
        "data_collection/nasa_firms_data.csv"
    )

    nasa_result = calculate_reliability(
        source_name="NASA FIRMS",
        data=nasa_data,
        required_fields=[
            "latitude",
            "longitude",
            "acq_date",
            "confidence",
            "frp"
        ]
    )

    print("\nRELIABILITY-AWARE DATA FUSION")
    print("=" * 40)

    for result in [weather_result, nasa_result]:
        print(f"\nSource: {result['source']}")
        print(f"Reliability: {result['reliability_score']}")
        print(f"Status: {result['status']}")
        print(
            f"Observations available: "
            f"{result['observation_available']}"
        )
        print(f"Issues: {result['issues']}")
