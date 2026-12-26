import json
from pathlib import Path

import numpy as np
from sklearn.ensemble import IsolationForest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FUSED_DATA_FILE = PROJECT_ROOT / "data_fusion" / "fused_data.json"


def generate_training_data():
    """Create synthetic normal telemetry for model training."""

    rng = np.random.default_rng(42)

    return rng.normal(
        loc=[70, 20, 60],
        scale=[12, 8, 15],
        size=(300, 3)
    )


def detect_anomalies():
    """Identify unusual patterns in simulated telemetry."""

    if not FUSED_DATA_FILE.exists():
        raise FileNotFoundError(
            "Fused data not found. Run data integration first."
        )

    with open(FUSED_DATA_FILE, "r", encoding="utf-8") as file:
        fused_data = json.load(file)

    soldier = fused_data["data_sources"]["soldier_simulation"]
    drone = fused_data["data_sources"]["drone_simulation"]

    training_data = generate_training_data()

    model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    model.fit(training_data)

    # Feature order: battery, movement speed, activity indicator
    soldier_speed = {
        "STATIONARY": 0,
        "RESTING": 0,
        "WALKING": 5,
        "MOVING": 15
    }.get(soldier.get("activity"), 0)

    drone_speed = drone.get("speed_kmh", 0)

    soldier_features = np.array([[
        soldier.get("battery_percent", 0),
        soldier_speed,
        1
    ]])

    drone_features = np.array([[
        drone.get("battery_percent", 0),
        drone_speed,
        2
    ]])

    results = []

    for entity, features in [
        ("SIM_SOLDIER_001", soldier_features),
        ("SIM_DRONE_001", drone_features)
    ]:

        prediction = model.predict(features)[0]
        score = model.decision_function(features)[0]

        status = (
            "UNUSUAL_PATTERN"
            if prediction == -1
            else "NORMAL_PATTERN"
        )

        results.append({
            "entity_id": entity,
            "analysis_status": status,
            "anomaly_score": round(float(score), 4),
            "analysis_type": "Synthetic telemetry anomaly detection"
        })

    output = {
        "module": "Anomaly Detection",
        "model": "Isolation Forest",
        "data_type": "Synthetic simulation",
        "results": results
    }

    output_file = PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nANOMALY DETECTION RESULTS")
    print("=" * 45)

    for result in results:
        print("\nEntity:", result["entity_id"])
        print("Status:", result["analysis_status"])
        print("Anomaly score:", result["anomaly_score"])

    print("\nResults saved to:", output_file)

    return output


if __name__ == "__main__":
    detect_anomalies()
