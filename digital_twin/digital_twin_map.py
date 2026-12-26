import json
from pathlib import Path
import folium


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FUSED_DATA_FILE = PROJECT_ROOT / "data_fusion" / "fused_data.json"
ANOMALY_FILE = PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"
MAP_OUTPUT_FILE = PROJECT_ROOT / "digital_twin" / "digital_twin_map.html"


def create_digital_twin():

    print("\nDIGITAL TWIN - ANOMALY VISUALIZATION")
    print("=" * 50)

    for file_path in [FUSED_DATA_FILE, ANOMALY_FILE]:
        if not file_path.exists():
            raise FileNotFoundError(f"Required file missing: {file_path}")

    with open(FUSED_DATA_FILE, "r", encoding="utf-8") as file:
        fused_data = json.load(file)

    with open(ANOMALY_FILE, "r", encoding="utf-8") as file:
        anomaly_data = json.load(file)

    sources = fused_data["data_sources"]

    soldier = sources["soldier_simulation"]
    drone = sources["drone_simulation"]
    weather = sources["weather"]

    center_lat = soldier["latitude"]
    center_lon = soldier["longitude"]

    twin_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12,
        tiles="OpenStreetMap"
    )

    # Simulated soldier marker
    folium.Marker(
        location=[soldier["latitude"], soldier["longitude"]],
        popup=(
            f"Entity: {soldier['entity_id']}<br>"
            f"Activity: {soldier['activity']}<br>"
            f"Battery: {soldier['battery_percent']}%<br>"
            "Data Type: SIMULATED"
        ),
        tooltip="Simulated Soldier",
        icon=folium.Icon(color="blue", icon="user")
    ).add_to(twin_map)

    # Illustrative drone marker
    drone_lat = center_lat + 0.015
    drone_lon = center_lon + 0.015

    folium.Marker(
        location=[drone_lat, drone_lon],
        popup=(
            f"Entity: {drone['entity_id']}<br>"
            f"Altitude: {drone['altitude_m']} m<br>"
            f"Speed: {drone['speed_kmh']} km/h<br>"
            f"Battery: {drone['battery_percent']}%<br>"
            "Location: Illustrative only"
        ),
        tooltip="Simulated Drone - Illustrative Location",
        icon=folium.Icon(color="green", icon="plane")
    ).add_to(twin_map)

    # Weather information
    weather_info = f"""
    <b>ENVIRONMENTAL OBSERVATIONS</b><br>
    Source: Open-Meteo<br>
    Temperature: {weather.get('temperature_c')} °C<br>
    Humidity: {weather.get('humidity_percent')} %<br>
    Wind Speed: {weather.get('wind_speed_kmh')} km/h
    """

    folium.Marker(
        location=[center_lat, center_lon],
        popup=folium.Popup(weather_info, max_width=300),
        tooltip="Environmental Information",
        icon=folium.Icon(color="orange", icon="info-sign")
    ).add_to(twin_map)

    # Anomaly visualization
    anomaly_count = 0

    for result in anomaly_data.get("results", []):

        entity = result.get("entity_id")
        status = result.get("analysis_status")
        score = result.get("anomaly_score")

        if entity == soldier["entity_id"]:
            marker_location = [soldier["latitude"], soldier["longitude"]]

        elif entity == drone["entity_id"]:
            marker_location = [drone_lat, drone_lon]

        else:
            continue

        if status == "UNUSUAL_PATTERN":
            marker_color = "red"
        else:
            marker_color = "darkgreen"

        popup_text = f"""
        <b>ANOMALY ANALYSIS</b><br>
        Entity: {entity}<br>
        Status: {status}<br>
        Anomaly Score: {score}<br>
        Analysis: Synthetic telemetry only
        """

        folium.CircleMarker(
            location=marker_location,
            radius=12,
            color=marker_color,
            fill=True,
            fill_color=marker_color,
            fill_opacity=0.65,
            popup=folium.Popup(popup_text, max_width=300),
            tooltip=f"{entity}: {status}"
        ).add_to(twin_map)

        anomaly_count += 1

    # Map title and simulation notice
    title_html = """
    <div style="
        position: fixed;
        top: 10px;
        left: 50px;
        z-index: 9999;
        background: white;
        padding: 10px;
        border: 2px solid grey;
        border-radius: 5px;">
        <b>AI DEFENCE SURVEILLANCE - DIGITAL TWIN</b><br>
        <small>Blue: Soldier | Green: Drone</small><br>
        <small>Red circle: Unusual statistical pattern</small><br>
        <small>All entity telemetry is synthetic.</small>
    </div>
    """

    twin_map.get_root().html.add_child(
        folium.Element(title_html)
    )

    twin_map.save(str(MAP_OUTPUT_FILE))

    print("Digital Twin map updated successfully.")
    print("Anomaly markers added:", anomaly_count)
    print("Saved to:", MAP_OUTPUT_FILE)

    return MAP_OUTPUT_FILE


if __name__ == "__main__":
    create_digital_twin()
