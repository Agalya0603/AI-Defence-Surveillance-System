import os
import json
from pathlib import Path
from datetime import datetime, timezone

from dotenv import load_dotenv
from google import genai


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPORT_FILE = PROJECT_ROOT / "decision_intelligence" / "evidence_report.json"
OUTPUT_FILE = PROJECT_ROOT / "decision_intelligence" / "gemini_explanation.json"

load_dotenv(PROJECT_ROOT / ".env")


def generate_explanation():

    print("\nGEMINI AI EXPLANATION ENGINE")
    print("=" * 45)

    if not REPORT_FILE.exists():
        raise FileNotFoundError(
            "Evidence report not found. Run evidence_engine.py first."
        )

    with open(REPORT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("\nGemini API key is not configured.")
        print("Add GEMINI_API_KEY to your .env file first.")

        output = {
            "status": "SKIPPED",
            "reason": "Gemini API key is not configured",
            "generated_at": datetime.now(timezone.utc).isoformat()
        }

    else:
        print("\nPreparing evidence for Gemini...")

        # Send only the required structured project evidence.
        evidence = {
            "system_type": report.get("system_type"),
            "evidence_summary": report.get("evidence_summary"),
            "reliability_reports": report.get("reliability_reports"),
            "anomaly_results": report.get("anomaly_results"),
            "causal_effect": (
                report.get("causal_analysis", {}).get(
                    "estimated_causal_effect"
                )
                if report.get("causal_analysis") else None
            ),
            "counterfactual_comparison": (
                report.get("counterfactual_analysis", {}).get(
                    "comparison"
                )
                if report.get("counterfactual_analysis") else None
            ),
            "limitations": report.get("limitations")
        }

        prompt = f"""
You are an analytical reporting assistant.

Explain the following project evidence in simple professional English.

Requirements:
1. Summarize the available data sources.
2. Explain the unusual statistical patterns.
3. Explain the synthetic causal analysis.
4. Compare the two counterfactual scenarios.
5. Mention data limitations and uncertainty.
6. Recommend human review of the evidence.

Important restrictions:
- Do not classify anything as a real-world threat.
- Do not invent missing information.
- Do not claim that statistical anomalies prove suspicious activity.
- Clearly identify synthetic simulation results.
- Do not present causal estimates as proven real-world causation.
- Do not make operational or military recommendations.

PROJECT EVIDENCE:
{json.dumps(evidence, indent=2)}
"""

        try:
            client = genai.Client(api_key=api_key)

            print("Requesting Gemini explanation...")

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            explanation = response.text

            if not explanation:
                raise ValueError("Gemini returned an empty explanation.")

            output = {
                "status": "SUCCESS",
                "model": "gemini-3.5-flash-lite",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "explanation": explanation,
                "data_type": "Evidence-based synthetic project report"
            }

        except Exception as error:
            print("\nGemini API request failed.")
            print("Error:", str(error))

            output = {
                "status": "FAILED",
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "error": str(error)
            }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, indent=4)

    print("\nGEMINI REPORT STATUS:", output["status"])

    if output["status"] == "SUCCESS":
        print("\nGENERATED EXPLANATION")
        print("=" * 45)
        print(output["explanation"])

    print("\nSaved to:", OUTPUT_FILE)

    return output


if __name__ == "__main__":
    generate_explanation()
