import json
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FUSED_DATA_FILE = PROJECT_ROOT / "data_fusion" / "fused_data.json"
ANOMALY_FILE = PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"


def load_json(file_path):
    if not file_path.exists():
        raise FileNotFoundError(f"Required file not found: {file_path}")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def data_collection_agent(state):
    """Load integrated environmental and simulated telemetry data."""

    state["fused_data"] = load_json(FUSED_DATA_FILE)
    state["collection_status"] = "COMPLETED"

    return state


def reliability_agent(state):
    """Review the reliability and availability of collected sources."""

    reports = state["fused_data"].get("reliability_reports", [])

    state["reliability_summary"] = [
        {
            "source": report.get("source"),
            "score": report.get("reliability_score"),
            "status": report.get("status"),
            "observations_available": report.get(
                "observation_available"
            )
        }
        for report in reports
    ]

    state["reliability_status"] = (
        "REVIEW_REQUIRED"
        if any(
            report.get("status") in ["FAILED", "LOW"]
            for report in reports
        )
        else "AVAILABLE_WITH_SOURCE_STATUS"
    )

    return state


def anomaly_detection_agent(state):
    """Load statistical anomaly analysis results."""

    state["anomaly_data"] = load_json(ANOMALY_FILE)

    state["anomaly_summary"] = state["anomaly_data"].get(
        "results", []
    )

    return state


def decision_intelligence_agent(state):
    """Prepare evidence-based decision support information."""

    state["decision_summary"] = {
        "data_collection": state["collection_status"],
        "reliability": state["reliability_status"],
        "anomaly_results": state["anomaly_summary"],
        "decision_type": "Human-reviewed analytical information",
        "limitations": [
            "Telemetry is synthetically generated.",
            "Anomaly labels indicate statistical outliers only.",
            "No real-world threat conclusion is made.",
            "Empty observations do not prove absence of an event."
        ]
    }

    state["workflow_status"] = "ANALYSIS_COMPLETED"

    return state


def run_agent_workflow():
    """Execute the initial multi-agent workflow."""

    print("\nSELF-ADAPTIVE MULTI-AGENT AI")
    print("=" * 45)

    state = {}

    agents = [
        ("Data Collection Agent", data_collection_agent),
        ("Reliability Agent", reliability_agent),
        ("Anomaly Detection Agent", anomaly_detection_agent),
        ("Decision Intelligence Agent", decision_intelligence_agent)
    ]

    for agent_name, agent_function in agents:
        print(f"\nRunning: {agent_name}")
        state = agent_function(state)
        print("Status: COMPLETED")

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workflow_status": state["workflow_status"],
        "decision_support": state["decision_summary"]
    }

    output_file = PROJECT_ROOT / "agents" / "agent_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nWORKFLOW SUMMARY")
    print("=" * 45)
    print("Workflow:", output["workflow_status"])
    print("Reliability:", state["reliability_status"])
    print("Entities analysed:", len(state["anomaly_summary"]))
    print("Saved to:", output_file)

    return output


if __name__ == "__main__":
    run_agent_workflow()
