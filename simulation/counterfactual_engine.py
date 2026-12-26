import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_counterfactual_simulation():

    print("\nCOUNTERFACTUAL WHAT-IF SIMULATION")
    print("=" * 45)

    # Reproducible synthetic experiment
    rng = np.random.default_rng(42)
    sample_count = 1000

    baseline_variability = rng.normal(
        0, 1, sample_count
    )

    # Scenario A: Environmental stress = 0
    scenario_a = (
        1.2 * baseline_variability
        + rng.normal(0, 1, sample_count)
    )

    # Scenario B: Environmental stress = 1
    scenario_b = (
        2.0
        + 1.2 * baseline_variability
        + rng.normal(0, 1, sample_count)
    )

    mean_a = float(np.mean(scenario_a))
    mean_b = float(np.mean(scenario_b))

    difference = mean_b - mean_a

    scenario_results = {
        "scenario_a": {
            "name": "Normal Environmental Condition",
            "environmental_stress": 0,
            "mean_telemetry_deviation": round(mean_a, 4)
        },

        "scenario_b": {
            "name": "Increased Environmental Stress",
            "environmental_stress": 1,
            "mean_telemetry_deviation": round(mean_b, 4)
        }
    }

    output = {
        "module": "Counterfactual What-If Simulation",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_type": "Synthetic scenarios",
        "sample_count": sample_count,
        "scenarios": scenario_results,
        "comparison": {
            "mean_difference": round(difference, 4),
            "interpretation": (
                "Difference in average simulated telemetry "
                "deviation between the two scenarios."
            )
        },
        "limitations": [
            "Both scenarios use synthetic data.",
            "The comparison depends on the assumed mathematical model.",
            "Results are not real-world predictions.",
            "This simulation does not establish actual causation."
        ]
    }

    output_file = (
        PROJECT_ROOT
        / "simulation"
        / "counterfactual_results.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nSCENARIO A")
    print("Condition: Normal")
    print("Mean deviation:", round(mean_a, 4))

    print("\nSCENARIO B")
    print("Condition: Increased environmental stress")
    print("Mean deviation:", round(mean_b, 4))

    print("\nSCENARIO COMPARISON")
    print("Mean difference:", round(difference, 4))

    print("\nResults saved to:", output_file)

    return output


if __name__ == "__main__":
    run_counterfactual_simulation()
