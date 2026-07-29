"""Nœud 1: Ingestion : lit le fichier de logs JSON et ne garde que les entrées valides."""

import json

from state import AppState

# Vérification des champs principaux
REQUIRED_FIELDS = [
    "timestamp",
    "cpu_usage",
    "memory_usage",
    "latency_ms",
    "disk_usage",
    "network_in_kbps",
    "network_out_kbps",
    "io_wait",
    "thread_count",
    "active_connections",
    "error_rate",
    "uptime_seconds",
    "temperature_celsius",
    "power_consumption_watts",
    "service_status",
]

# Vérification des sous-champs de service_status
REQUIRED_SERVICES = [
    "database",
    "api_gateway",
    "cache",
]


def ingest(state: AppState) -> AppState:
    with open(state["log_path"], encoding="utf-8") as f:
        raw = json.load(f)

    raw_logs = raw if isinstance(raw, list) else [raw]
    validated: list[dict] = []
    errors: list[str] = []

    for i, entry in enumerate(raw_logs):
        missing = [field for field in REQUIRED_FIELDS if field not in entry]
        if missing:
            errors.append(f"Entrée {i}: champs manquants {missing}, entrée ignorée.")
            continue

        missing_services = [s for s in REQUIRED_SERVICES if s not in entry["service_status"]]
        if missing_services:
            errors.append(f"Entrée {i}: services manquants {missing_services}, entrée ignorée.")
            continue

        validated.append(entry)

    if not validated:
        raise ValueError("Aucune entrée de log valide dans le fichier fourni.")

    return {**state, "raw_logs": raw_logs, "validated_logs": validated, "errors": errors}
