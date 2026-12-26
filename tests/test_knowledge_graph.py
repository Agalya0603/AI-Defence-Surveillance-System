import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GRAPH_FILE = PROJECT_ROOT / "knowledge_graph" / "knowledge_graph.json"
GRAPHML_FILE = PROJECT_ROOT / "knowledge_graph" / "knowledge_graph.graphml"


def test_knowledge_graph_files_exist():
    assert GRAPH_FILE.exists()
    assert GRAPHML_FILE.exists()


def test_knowledge_graph_structure():
    with open(GRAPH_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert data["directed"] is True
    assert isinstance(data["nodes"], list)
    assert isinstance(data["edges"], list)


def test_required_nodes_exist():
    with open(GRAPH_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    node_ids = {node["id"] for node in data["nodes"]}

    required_nodes = {
        "SYSTEM",
        "WEATHER",
        "NASA_FIRMS",
        "SIM_SOLDIER_001",
        "SIM_DRONE_001",
        "ANOMALY_ENGINE",
        "CAUSAL_ENGINE",
        "environmental_stress",
        "telemetry_deviation",
        "baseline_variability",
    }

    assert required_nodes.issubset(node_ids)


def test_graph_relationships_are_valid():
    with open(GRAPH_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    node_ids = {node["id"] for node in data["nodes"]}

    for edge in data["edges"]:
        assert edge["source"] in node_ids
        assert edge["target"] in node_ids
        assert "relationship" in edge


def test_expected_graph_counts():
    with open(GRAPH_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    assert len(data["nodes"]) == 10
    assert len(data["edges"]) == 11
