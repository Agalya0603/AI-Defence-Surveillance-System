import random
import json
from datetime import datetime, timezone


def generate_soldier_data():
    """Generate synthetic soldier telemetry for software testing."""

    return {
        "entity_id": "SIM_SOLDIER_001",
        "data_type": "simulated",
        "latitude": round(random.uniform(12.90, 13.15), 6),
        "longitude": round(random.uniform(80.15, 80.35), 6),
        "activity": random.choice([
            "STATIONARY",
            "WALKING",
            "RESTING",
            "MOVING"
        ]),
        "battery_percent": random.randint(40, 100),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def generate_drone_data():
    """Generate synthetic drone telemetry for software testing."""

    return {
        "entity_id": "SIM_DRONE_001",
        "data_type": "simulated",
        "altitude_m": round(random.uniform(20, 100), 2),
        "speed_kmh": round(random.uniform(0, 40), 2),
        "battery_percent": random.randint(30, 100),
        "status": random.choice([
            "IDLE",
            "ACTIVE",
            "RETURNING",
            "LOW_BATTERY"
        ]),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def collect_simulation_data():
    """Collect synthetic soldier and drone test data."""

    soldier = generate_soldier_data()
    drone = generate_drone_data()

    result = {
        "collection_source": "SYNTHETIC_SIMULATION",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "soldier_data": soldier,
        "drone_data": drone
    }

    output_file = "data_collection/simulation_data.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("\nSIMULATED DATA COLLECTION")
    print("=" * 40)

    print("\nSOLDIER TELEMETRY")
    print(json.dumps(soldier, indent=4))

    print("\nDRONE TELEMETRY")
    print(json.dumps(drone, indent=4))

    print("\nSaved to:", output_file)

    return result


if __name__ == "__main__":
    collect_simulation_data()
