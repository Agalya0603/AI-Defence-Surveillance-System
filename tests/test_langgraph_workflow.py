import json
from pathlib import Path


def load_workflow_results():
    path = Path("agents/langgraph_results.json")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def test_workflow_file_exists():
    assert Path("agents/langgraph_results.json").exists()


def test_workflow_completed():
    data = load_workflow_results()

    assert data["workflow_engine"] == "LangGraph"
    assert data["workflow_status"] == "COMPLETED"


def test_all_agents_completed():
    data = load_workflow_results()
    decision = data["decision_support"]

    assert decision["collection_status"] == "COMPLETED"
    assert decision["anomaly_status"] == "COMPLETED"


def test_human_review_required():
    data = load_workflow_results()
    decision = data["decision_support"]

    assert decision["review_required"] is True
