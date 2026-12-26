import json
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from dowhy import CausalModel


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def generate_synthetic_scenarios():
    """Generate controlled synthetic data for causal analysis."""

    rng = np.random.default_rng(42)
    sample_count = 1000

    baseline_variability = rng.normal(0, 1, sample_count)

    environmental_stress = (
        0.8 * baseline_variability
        + rng.normal(0, 1, sample_count)
        > 0.2
    ).astype(int)

    telemetry_deviation = (
        2.0 * environmental_stress
        + 1.2 * baseline_variability
        + rng.normal(0, 1, sample_count)
    )

    return pd.DataFrame({
        "environmental_stress": environmental_stress,
        "baseline_variability": baseline_variability,
        "telemetry_deviation": telemetry_deviation
    })


def perform_causal_analysis():

    print("\nCAUSAL REASONING MODULE")
    print("=" * 45)

    data = generate_synthetic_scenarios()

    causal_graph = """
    digraph {
        baseline_variability -> environmental_stress;
        baseline_variability -> telemetry_deviation;
        environmental_stress -> telemetry_deviation;
    }
    """

    print("\n[1] Synthetic scenario data generated")
    print("Records:", len(data))

    model = CausalModel(
        data=data,
        treatment="environmental_stress",
        outcome="telemetry_deviation",
        graph=causal_graph
    )

    print("\n[2] Identifying causal effect...")

    identified_estimand = model.identify_effect(
        proceed_when_unidentifiable=False
    )

    print("Causal estimand identified.")

    print("\n[3] Estimating causal effect...")

    estimate = model.estimate_effect(
        identified_estimand,
        method_name="backdoor.linear_regression"
    )

    causal_effect = float(estimate.value)

    print("Estimated effect:", round(causal_effect, 4))

    output = {
        "module": "Causal Reasoning",
        "framework": "DoWhy",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "data_type": "Synthetic experimental scenarios",
        "sample_count": len(data),
        "treatment": "environmental_stress",
        "outcome": "telemetry_deviation",
        "confounder": "baseline_variability",
        "estimated_causal_effect": round(causal_effect, 4),
        "interpretation": (
            "Estimated effect of changing the simulated "
            "environmental stress variable on telemetry deviation."
        ),
        "assumptions": [
            "The causal graph represents the assumed relationships.",
            "The synthetic data follows the defined generation process.",
            "The estimate is not evidence of real-world causation."
        ]
    }

    output_file = PROJECT_ROOT / "causal_ai" / "causal_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nCAUSAL ANALYSIS SUMMARY")
    print("=" * 45)
    print("Treatment:", output["treatment"])
    print("Outcome:", output["outcome"])
    print("Confounder:", output["confounder"])
    print("Estimated effect:", output["estimated_causal_effect"])
    print("\nSaved to:", output_file)

    return output


if __name__ == "__main__":
    perform_causal_analysis()
