"""Nœud 2: Analyse : calcule les statistiques (min/max/moyenne) par métrique."""

from statistics import mean

from state import AppState

# uniquement les métriques utilisées par les insights 
NUMERIC_FIELDS = [
    "cpu_usage",
    "memory_usage",
    "latency_ms",
    "disk_usage",
    "error_rate",
    "uptime_seconds",
    "temperature_celsius",
]

def analyze(state: AppState) -> AppState:
    logs = state["validated_logs"]

    stats = {
        field: {
            "avg": round(mean(entry[field] for entry in logs), 4),
            "max": max(entry[field] for entry in logs),
            "min": min(entry[field] for entry in logs),
        }
        for field in NUMERIC_FIELDS
    }

    # entrée la plus récente = référence pour le statut "instantané" des services
    latest_entry = max(logs, key=lambda entry: entry["timestamp"])

    insights = {
        "average_latency_ms": stats["latency_ms"]["avg"],
        "max_cpu_usage": stats["cpu_usage"]["max"],
        "max_memory_usage": stats["memory_usage"]["max"],
        "error_rate": stats["error_rate"]["avg"],
        "uptime_seconds": stats["uptime_seconds"]["max"],
    }

    return {**state, "stats": stats, "insights": insights, "latest_entry": latest_entry }
