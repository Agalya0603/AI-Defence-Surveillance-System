import json
from pathlib import Path
from datetime import datetime, timezone

import networkx as nx


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_json(file_path):
    if not file_path.exists():
        return None

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_knowledge_graph():

    print("\nKNOWLEDGE GRAPH INTELLIGENCE")
    print("=" * 45)

    graph = nx.DiGraph()

    fused_data = load_json(
        PROJECT_ROOT / "data_fusion" / "fused_data.json"
    )

    anomaly_data = load_json(
        PROJECT_ROOT / "anomaly_detection" / "anomaly_results.json"
    )

    causal_data = load_json(
        PROJECT_ROOT / "causal_ai" / "causal_results.json"
    )

    # Main system node
    graph.add_node(
        "SYSTEM",
        node_type="System",
        description="AI decision support platform"
    )

    # Data source nodes
    graph.add_node(
        "WEATHER",
        node_type="Environmental Data",
        source="Open-Meteo"
    )

    graph.add_node(
        "NASA_FIRMS",
        node_type="Satellite Data",
        source="NASA FIRMS"
    )

    graph.add_edge("SYSTEM", "WEATHER", relationship="collects")
    graph.add_edge("SYSTEM", "NASA_FIRMS", relationship="collects")

    # Simulated entities
    if fused_data:

        sources = fused_data.get("data_sources", {})

        for key, node_id in [
            ("soldier_simulation", "SIM_SOLDIER_001"),
            ("drone_simulation", "SIM_DRONE_001")
        ]:

            entity = sources.get(key)

            if entity:
                graph.add_node(
                    node_id,
                    node_type="Simulated Entity",
                    data_type=entity.get("data_type", "simulated"),
                    activity=entity.get(
                        "activity",
                        entity.get("status", "UNKNOWN")
                    )
                )

                graph.add_edge(
                    node_id,
                    "SYSTEM",
                    relationship="sends_simulated_telemetry"
                )

    # Anomaly result relationships
    graph.add_node(
        "ANOMALY_ENGINE",
        node_type="Analysis Module"
    )

    if anomaly_data:

        for result in anomaly_data.get("results", []):

            entity_id = result.get("entity_id")

            if entity_id:
                if entity_id not in graph:
                    graph.add_node(
                        entity_id,
                        node_type="Simulated Entity"
                    )

                graph.add_edge(
                    entity_id,
                    "ANOMALY_ENGINE",
                    relationship="analysed_by",
                    analysis_status=result.get("analysis_status")
                )

    # Causal reasoning relationships
    graph.add_node(
        "CAUSAL_ENGINE",
        node_type="Analysis Module"
    )

    if causal_data:

        treatment = causal_data.get("treatment")
        outcome = causal_data.get("outcome")
        confounder = causal_data.get("confounder")

        for variable in [treatment, outcome, confounder]:

            if variable:
                graph.add_node(
                    variable,
                    node_type="Causal Variable"
                )

        if treatment and outcome:
            graph.add_edge(
                treatment,
                outcome,
                relationship="assumed_causal_relationship"
            )

        if confounder and treatment:
            graph.add_edge(
                confounder,
                treatment,
                relationship="assumed_confounding_relationship"
            )

        if confounder and outcome:
            graph.add_edge(
                confounder,
                outcome,
                relationship="assumed_confounding_relationship"
            )

        graph.add_edge(
            "SYSTEM",
            "CAUSAL_ENGINE",
            relationship="uses_analysis_module"
        )

    graph.add_edge(
        "SYSTEM",
        "ANOMALY_ENGINE",
        relationship="uses_analysis_module"
    )

    # Export graph
    output_directory = PROJECT_ROOT / "knowledge_graph"

    json_output = output_directory / "knowledge_graph.json"
    graphml_output = output_directory / "knowledge_graph.graphml"

    graph_data = nx.node_link_data(graph)

    with open(json_output, "w", encoding="utf-8") as file:
        json.dump(graph_data, file, indent=4)

    nx.write_graphml(graph, graphml_output)

    print("\nKNOWLEDGE GRAPH SUMMARY")
    print("=" * 45)
    print("Total nodes:", graph.number_of_nodes())
    print("Total relationships:", graph.number_of_edges())
    print("Is directed graph:", graph.is_directed())

    print("\nNodes:")

    for node, attributes in graph.nodes(data=True):
        print("-", node, "|", attributes.get("node_type"))

    print("\nSaved files:")
    print(json_output)
    print(graphml_output)

    return graph


if __name__ == "__main__":
    build_knowledge_graph()
