import json
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_json(file_path):

    if not file_path.exists():
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except (OSError, json.JSONDecodeError):
        return None


def generate_evidence_report():

    print("\nEVIDENCE-BASED DECISION INTELLIGENCE")
    print("=" * 50)

    # Load previous module outputs
    fused_data = load_json(
        PROJECT_ROOT / "data_fusion" / "fused_data.json"
    )

    anomaly_data = load_json(
        PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"
    )

    agent_data = load_json(
        PROJECT_ROOT / "agents" / "langgraph_results.json"
    )

    causal_data = load_json(
        PROJECT_ROOT / "causal_ai" / "causal_results.json"
    )

    simulation_data = load_json(
        PROJECT_ROOT / "simulation" / "counterfactual_results.json"
    )

    # Reliability evidence
    reliability_reports = (
        fused_data.get("reliability_reports", [])
        if fused_data else []
    )

    # Anomaly evidence
    anomaly_results = (
        anomaly_data.get("results", [])
        if anomaly_data else []
    )

    unusual_entities = [
        item.get("entity_id")
        for item in anomaly_results
        if item.get("analysis_status") == "UNUSUAL_PATTERN"
    ]

    # Causal evidence
    causal_effect = (
        causal_data.get("estimated_causal_effect")
        if causal_data else None
    )

    # Counterfactual evidence
    comparison = (
        simulation_data.get("comparison", {})
        if simulation_data else {}
    )

    mean_difference = comparison.get("mean_difference")

    # Build evidence summary
    evidence = {
        "data_sources_reviewed": len(reliability_reports),
        "anomaly_entities_analysed": len(anomaly_results),
        "unusual_patterns_identified": unusual_entities,
        "causal_analysis_available": causal_effect is not None,
        "counterfactual_analysis_available": mean_difference is not None,
        "langgraph_status": (
            agent_data.get("workflow_status")
            if agent_data else "UNAVAILABLE"
        )
    }

    # Confidence must not be invented from anomaly scores.
    # This is a transparent completeness indicator only.
    available_modules = sum([
        fused_data is not None,
        anomaly_data is not None,
        agent_data is not None,
        causal_data is not None,
        simulation_data is not None
    ])

    evidence_completeness = round(
        (available_modules / 5) * 100, 2
    )

    limitations = [
        "Soldier and drone telemetry are synthetic.",
        "Anomaly labels indicate statistical outliers only.",
        "NASA FIRMS and Open-Meteo provide public environmental data.",
        "Causal estimates depend on assumed synthetic relationships.",
        "Counterfactual results are simulated scenario comparisons.",
        "Evidence completeness is not model accuracy or confidence.",
        "Human review is required before interpreting findings."
    ]

    report = {
        "report_title": "Evidence-Based Decision Support Report",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "system_type": "Simulation-based analytical decision support",
        "workflow_status": (
            "COMPLETED" if available_modules == 5
            else "PARTIALLY_AVAILABLE"
        ),
        "evidence_completeness_percent": evidence_completeness,
        "evidence_summary": evidence,
        "reliability_reports": reliability_reports,
        "anomaly_results": anomaly_results,
        "causal_analysis": causal_data,
        "counterfactual_analysis": simulation_data,
        "limitations": limitations,
        "human_review": {
            "required": True,
            "review_status": "PENDING",
            "final_decision": "NOT_YET_REVIEWED"
        }
    }

    output_file = (
        PROJECT_ROOT
        / "decision_intelligence"
        / "evidence_report.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # Console summary
    print("\nEVIDENCE SUMMARY")
    print("=" * 50)

    for key, value in evidence.items():
        print(f"{key}: {value}")

    print("\nEvidence completeness:", evidence_completeness, "%")
    print("Workflow status:", report["workflow_status"])

    print("\nHUMAN REVIEW")
    print("Required:", report["human_review"]["required"])
    print("Status:", report["human_review"]["review_status"])

    print("\nReport saved to:", output_file)

    return report


if __name__ == "__main__":
    generate_evidence_report()
