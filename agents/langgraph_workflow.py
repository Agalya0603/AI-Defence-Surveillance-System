import json
from pathlib import Path
from datetime import datetime, timezone
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END


PROJECT_ROOT = Path(__file__).resolve().parents[1]

FUSED_FILE = PROJECT_ROOT / "data_fusion" / "fused_data.json"
ANOMALY_FILE = PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"


class AgentState(TypedDict, total=False):
    fused_data: dict
    reliability_summary: list
    anomaly_summary: list
    collection_status: str
    reliability_status: str
    anomaly_status: str
    workflow_route: str
    decision_summary: dict


def read_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# Agent 1: Data Collection
def data_collection_agent(state: AgentState):

    print("\n[Agent 1] Data Collection Agent")

    if not FUSED_FILE.exists():
        return {
            "collection_status": "FAILED",
            "fused_data": {}
        }

    try:
        data = read_json(FUSED_FILE)

        print("Integrated data loaded successfully.")

        return {
            "fused_data": data,
            "collection_status": "COMPLETED"
        }

    except (OSError, json.JSONDecodeError):
        return {
            "collection_status": "FAILED",
            "fused_data": {}
        }


# Agent 2: Reliability Analysis
def reliability_agent(state: AgentState):

    print("\n[Agent 2] Reliability Agent")

    reports = state.get(
        "fused_data", {}
    ).get("reliability_reports", [])

    summary = []

    for report in reports:
        summary.append({
            "source": report.get("source"),
            "score": report.get("reliability_score"),
            "status": report.get("status"),
            "observations_available": report.get(
                "observation_available"
            )
        })

    problematic_sources = [
        item["source"]
        for item in summary
        if item["status"] in ["FAILED", "LOW"]
    ]

    status = (
        "REVIEW_REQUIRED"
        if problematic_sources
        else "AVAILABLE_WITH_SOURCE_STATUS"
    )

    print("Sources reviewed:", len(summary))
    print("Reliability status:", status)

    return {
        "reliability_summary": summary,
        "reliability_status": status
    }


# Conditional routing
def choose_next_agent(state: AgentState):

    if state.get("collection_status") != "COMPLETED":
        print("\nAdaptive route: Skipping anomaly analysis.")
        return "decision"

    print("\nAdaptive route: Proceeding to anomaly analysis.")
    return "anomaly"


# Agent 3: Anomaly Analysis
def anomaly_agent(state: AgentState):

    print("\n[Agent 3] Anomaly Detection Agent")

    if not ANOMALY_FILE.exists():
        print("Anomaly results unavailable. Using fallback.")

        return {
            "anomaly_summary": [],
            "anomaly_status": "SKIPPED_UNAVAILABLE"
        }

    try:
        data = read_json(ANOMALY_FILE)
        results = data.get("results", [])

        print("Entities analysed:", len(results))

        return {
            "anomaly_summary": results,
            "anomaly_status": "COMPLETED"
        }

    except (OSError, json.JSONDecodeError):
        return {
            "anomaly_summary": [],
            "anomaly_status": "FAILED"
        }


# Agent 4: Decision Intelligence
def decision_agent(state: AgentState):

    print("\\n[Agent 4] Decision Intelligence Agent")

    anomaly_results = state.get("anomaly_summary", [])
    reliability_reports = state.get("reliability_summary", [])

    unusual_entities = [
        item.get("entity_id")
        for item in anomaly_results
        if item.get("analysis_status") == "UNUSUAL_PATTERN"
    ]

    unavailable_sources = [
        item.get("source")
        for item in reliability_reports
        if item.get("observations_available") is False
        or item.get("status") in ["FAILED", "LOW", "NO_OBSERVATIONS"]
    ]

    review_required = bool(
        unusual_entities
        or unavailable_sources
        or state.get("collection_status") != "COMPLETED"
        or state.get("anomaly_status") != "COMPLETED"
    )

    summary = {
        "collection_status": state.get("collection_status"),
        "reliability_status": state.get("reliability_status"),
        "anomaly_status": state.get(
            "anomaly_status", "NOT_EXECUTED"
        ),
        "reliability_reports": reliability_reports,
        "anomaly_results": anomaly_results,
        "unusual_entities_requiring_review": unusual_entities,
        "sources_without_observations": unavailable_sources,
        "review_required": review_required,
        "limitations": [
            "Soldier and drone telemetry are synthetic.",
            "Anomaly labels indicate statistical outliers only.",
            "Public environmental data is not defence intelligence.",
            "Missing observations do not indicate source failure.",
            "Human review is required before interpreting results."
        ]
    }

    print("Unusual entities:", len(unusual_entities))
    print("Sources without observations:", len(unavailable_sources))
    print("Human review required:", review_required)
    print("Decision support summary generated.")

    return {
        "decision_summary": summary
    }


# Build LangGraph
workflow = StateGraph(AgentState)

workflow.add_node("collection", data_collection_agent)
workflow.add_node("reliability", reliability_agent)
workflow.add_node("anomaly", anomaly_agent)
workflow.add_node("decision", decision_agent)

workflow.add_edge(START, "collection")
workflow.add_edge("collection", "reliability")

workflow.add_conditional_edges(
    "reliability",
    choose_next_agent,
    {
        "anomaly": "anomaly",
        "decision": "decision"
    }
)

workflow.add_edge("anomaly", "decision")
workflow.add_edge("decision", END)

app = workflow.compile()


def run_workflow():

    print("\nLANGGRAPH MULTI-AGENT WORKFLOW")
    print("=" * 45)

    result = app.invoke({})

    output = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "workflow_engine": "LangGraph",
        "workflow_status": "COMPLETED",
        "decision_support": result.get("decision_summary", {})
    }

    output_file = PROJECT_ROOT / "agents" / "langgraph_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nWORKFLOW SUMMARY")
    print("=" * 45)
    print("Engine: LangGraph")
    print("Collection:", result.get("collection_status"))
    print("Reliability:", result.get("reliability_status"))
    print("Anomaly:", result.get("anomaly_status", "NOT EXECUTED"))
    print("Saved to:", output_file)


if __name__ == "__main__":
    run_workflow()
