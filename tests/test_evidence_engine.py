import json
from pathlib import Path


def load_evidence_report():
    path = Path("decision_intelligence/evidence_report.json")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def test_evidence_report_exists():
    assert Path("decision_intelligence/evidence_report.json").exists()


def test_evidence_report_structure():
    data = load_evidence_report()

    assert isinstance(data, dict)
    assert data["workflow_status"] == "COMPLETED"

    summary = data["evidence_summary"]

    assert summary["data_sources_reviewed"] == 4
    assert summary["anomaly_entities_analysed"] == 2


def test_human_review_pending():
    data = load_evidence_report()

    review = data["human_review"]

    assert review["required"] is True
    assert review["review_status"] == "PENDING"
    assert review["final_decision"] == "NOT_YET_REVIEWED"


def test_evidence_completeness():
    data = load_evidence_report()

    assert data["evidence_completeness_percent"] == 100.0
