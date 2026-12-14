"""Nœud 5: Formatter : assemble le rapport final conforme au schéma et l'écrit sur disque."""

import json

from state import AppState


def export(state: AppState) -> AppState:
    report = {
        "timestamp": state["latest_entry"]["timestamp"],
        "insights": state["insights"],
        "anomalies": state["anomalies"],
        "recommendations": state["recommendations"],
        "service_status_summary": state["service_status_summary"],
        "predictive_analysis": state.get("predictive_analysis", {}),
    }

    output_path = state.get("output_path", "output.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return {**state, "report": report}
