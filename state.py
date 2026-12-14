"""État partagé entre les 5 nœuds du pipeline (LangGraph)."""

from typing import Any, TypedDict


class AppState(TypedDict, total=False):
    log_path: str
    output_path: str

    raw_logs: list[dict[str, Any]]
    validated_logs: list[dict[str, Any]]

    stats: dict[str, dict[str, float]]
    insights: dict[str, float]
    latest_entry: dict[str, Any]

    anomalies: list[dict[str, Any]]
    recommendations: list[dict[str, Any]]
    service_status_summary: dict[str, list[str]]

    report: dict[str, Any]
    errors: list[str]

    predictive_analysis: dict[str, str]
