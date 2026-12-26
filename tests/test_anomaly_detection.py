import json
from pathlib import Path


def load_anomaly_results():
    path = Path("anomaly_detection/anomaly_results.json")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def test_anomaly_results_file_exists():
    assert Path("anomaly_detection/anomaly_results.json").exists()


def test_anomaly_results_structure():
    data = load_anomaly_results()

    assert isinstance(data, dict)
    assert isinstance(data["results"], list)
    assert len(data["results"]) >= 1

    for item in data["results"]:
        assert "entity_id" in item
        assert "analysis_status" in item
        assert "anomaly_score" in item


def test_anomaly_status_values():
    data = load_anomaly_results()
    allowed_statuses = {"NORMAL_PATTERN", "UNUSUAL_PATTERN"}

    for item in data["results"]:
        assert item["analysis_status"] in allowed_statuses
