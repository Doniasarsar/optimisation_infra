"""Nœud 3: Détection : compare les pics observés à des seuils métier et qualifie la sévérité."""

from state import AppState

# metric -> (seuil, unité, description courte)
THRESHOLDS: dict[str, tuple[float, str, str]] = {
    "cpu_usage": (80, "%", "Utilisation CPU excessive"),
    "memory_usage": (80, "%", "Utilisation mémoire excessive"),
    "latency_ms": (200, "ms", "Latence applicative élevée"),
    "disk_usage": (85, "%", "Espace disque proche de la saturation"),
    "error_rate": (0.05, "", "Taux d'erreur anormalement élevé"),
    "temperature_celsius": (75, "°C", "Température matérielle élevée"),
}


def _severity(ratio: float) -> str:
    if ratio >= 1.3:
        return "high"
    if ratio >= 1.1:
        return "medium"
    return "low"


def detect(state: AppState) -> AppState:
    stats = state["stats"]
    anomalies = []

    for metric, (threshold, unit, description) in THRESHOLDS.items():
        value = stats[metric]["max"]
        if value <= threshold:
            continue
        anomalies.append(
            {
                "metric": metric,
                "value": value,
                "threshold": threshold,
                "severity": _severity(value / threshold),
                "description": f"{description} ({value}{unit} observé, seuil {threshold}{unit}).",
            }
        )

    summary: dict[str, list[str]] = {"online": [], "degraded": [], "offline": []}
    for service, status in state["latest_entry"]["service_status"].items():
        if status not in summary:
            status = "offline"
        summary[status].append(service)

    return {**state, "anomalies": anomalies, "service_status_summary": summary}
