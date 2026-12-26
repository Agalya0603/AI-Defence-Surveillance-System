import json
import random
import time

from datetime import datetime, timezone
from pathlib import Path

from database.database_manager import get_connection


# Synthetic simulation boundaries
LAT_MIN, LAT_MAX = 12.90, 13.15
LON_MIN, LON_MAX = 80.15, 80.35

SOLDIERS = [
    {"entity_id": "SIM_SOLDIER_001", "latitude": 13.0827, "longitude": 80.2707},
    {"entity_id": "SIM_SOLDIER_002", "latitude": 13.0604, "longitude": 80.2496},
    {"entity_id": "SIM_SOLDIER_003", "latitude": 13.1002, "longitude": 80.2901},
]

DRONES = [
    {"entity_id": "SIM_DRONE_001", "latitude": 13.0750, "longitude": 80.2600},
    {"entity_id": "SIM_DRONE_002", "latitude": 13.0950, "longitude": 80.2850},
]


def move_location(entity):
    """Generate small random movement inside the simulation area."""

    entity["latitude"] = round(
        max(LAT_MIN, min(LAT_MAX, entity["latitude"] + random.uniform(-0.0005, 0.0005))),
        6
    )

    entity["longitude"] = round(
        max(LON_MIN, min(LON_MAX, entity["longitude"] + random.uniform(-0.0005, 0.0005))),
        6
    )


def generate_soldier_telemetry(entity):
    move_location(entity)

    return {
        "entity_id": entity["entity_id"],
        "entity_type": "SOLDIER",
        "data_type": "SIMULATED",
        "latitude": entity["latitude"],
        "longitude": entity["longitude"],
        "heart_rate_bpm": random.randint(65, 125),
        "body_temperature_c": round(random.uniform(36.2, 38.0), 1),
        "battery_percent": random.randint(30, 100),
        "network_status": random.choice(["CONNECTED", "WEAK", "DISCONNECTED"]),
        "activity": random.choice(["STATIONARY", "WALKING", "RESTING", "MOVING"]),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def generate_drone_telemetry(entity):
    move_location(entity)

    return {
        "entity_id": entity["entity_id"],
        "entity_type": "DRONE",
        "data_type": "SIMULATED",
        "latitude": entity["latitude"],
        "longitude": entity["longitude"],
        "altitude_m": round(random.uniform(20, 100), 2),
        "speed_kmh": round(random.uniform(0, 40), 2),
        "battery_percent": random.randint(30, 100),
        "connection_status": random.choice(["CONNECTED", "WEAK", "DISCONNECTED"]),
        "status": random.choice(["IDLE", "ACTIVE", "RETURNING", "LOW_BATTERY"]),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


def save_telemetry(records):
    """Store each synthetic telemetry update in the existing database."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        for record in records:
            cursor.execute(
                """
                INSERT INTO data_records
                (source_name, data_type, record_data,
                 reliability_score, collection_time)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "LIVE_SIMULATION",
                    record["entity_type"],
                    json.dumps(record),
                    None,
                    record["timestamp"]
                )
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def collect_cycle():
    """Generate and save one simulation update for every entity."""

    records = []

    for soldier in SOLDIERS:
        records.append(generate_soldier_telemetry(soldier))

    for drone in DRONES:
        records.append(generate_drone_telemetry(drone))

    save_telemetry(records)

    print("\nSIMULATION UPDATE")
    print("=" * 55)

    for record in records:
        print(
            f'{record["entity_type"]}: {record["entity_id"]} | '
            f'Location: {record["latitude"]}, {record["longitude"]} | '
            f'Battery: {record["battery_percent"]}%'
        )

    print("Records saved:", len(records))

    return records


def run_simulation(interval_seconds=5, cycles=None):
    """Run repeated synthetic telemetry updates. Press Ctrl+C to stop."""

    cycle_count = 0

    print("\nLIVE SIMULATION ENGINE STARTED")
    print("Synthetic entities:", len(SOLDIERS) + len(DRONES))
    print("Update interval:", interval_seconds, "seconds")
    print("Press Ctrl+C to stop.")

    try:
        while cycles is None or cycle_count < cycles:
            collect_cycle()
            cycle_count += 1

            if cycles is None or cycle_count < cycles:
                time.sleep(interval_seconds)

    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")

    print("Total completed cycles:", cycle_count)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Synthetic soldier and drone telemetry simulator"
    )

    parser.add_argument("--interval", type=int, default=5)
    parser.add_argument("--cycles", type=int, default=None)

    args = parser.parse_args()

    if args.interval < 1:
        parser.error("Interval must be at least 1 second.")

    if args.cycles is not None and args.cycles < 1:
        parser.error("Cycles must be at least 1.")

    run_simulation(args.interval, args.cycles)
