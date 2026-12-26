import json
from pathlib import Path
import plotly.graph_objects as go


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "simulation" / "counterfactual_results.json"
OUTPUT_FILE = PROJECT_ROOT / "digital_twin" / "counterfactual_comparison.html"


def create_counterfactual_chart():

    print("\nCOUNTERFACTUAL SCENARIO VISUALIZATION")
    print("=" * 50)

    if not INPUT_FILE.exists():
        raise FileNotFoundError("Counterfactual results not found.")

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    scenarios = data["scenarios"]
    comparison = data["comparison"]

    scenario_a = scenarios["scenario_a"]
    scenario_b = scenarios["scenario_b"]

    names = [
        scenario_a["name"],
        scenario_b["name"]
    ]

    values = [
        scenario_a["mean_telemetry_deviation"],
        scenario_b["mean_telemetry_deviation"]
    ]

    figure = go.Figure()

    figure.add_trace(
        go.Bar(
            x=names,
            y=values,
            text=[f"{value:.3f}" for value in values],
            textposition="outside",
            name="Mean Telemetry Deviation",
            marker=dict(
                color=["#3498db", "#e67e22"]
            )
        )
    )

    figure.update_layout(
        title="Counterfactual What-If Scenario Comparison",
        xaxis_title="Simulated Environmental Scenarios",
        yaxis_title="Mean Telemetry Deviation",
        template="plotly_white",
        showlegend=False,
        annotations=[
            dict(
                x=0.5,
                y=1.15,
                xref="paper",
                yref="paper",
                text=(
                    f"Mean Difference: "
                    f"{comparison['mean_difference']:.4f}"
                ),
                showarrow=False,
                font=dict(size=14)
            )
        ]
    )

    figure.add_hline(
        y=0,
        line_dash="dash",
        line_color="gray"
    )

    figure.write_html(
        str(OUTPUT_FILE),
        include_plotlyjs=True
    )

    print("Scenario A:", scenario_a["mean_telemetry_deviation"])
    print("Scenario B:", scenario_b["mean_telemetry_deviation"])
    print("Mean Difference:", comparison["mean_difference"])
    print("\nChart created successfully.")
    print("Saved to:", OUTPUT_FILE)

    return OUTPUT_FILE


if __name__ == "__main__":
    create_counterfactual_chart()
