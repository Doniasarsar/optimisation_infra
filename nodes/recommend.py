"""Nœud 4: Recommandation LLM : génère une action corrective par anomalie via Gemini."""

import json
import os
from pathlib import Path

from google import genai
from google.genai import types

from state import AppState

PROMPT_PATH = Path(__file__).resolve().parent.parent / "prompts" / "recommendation.txt"

INSIGHT_LABELS = {
    "max_cpu_usage": ("Max CPU", "%"),
    "max_memory_usage": ("Max Memory", "%"),
    "average_latency_ms": ("Average latency", " ms"),
    "error_rate": ("Error rate", ""),
    "uptime_seconds": ("Uptime", " s"),
}


def _format_insights(insights: dict) -> str:
    return "\n".join(f"- {label} : {insights[key]}{unit}" for key, (label, unit) in INSIGHT_LABELS.items())


def _format_anomalies(anomalies: list[dict]) -> str:
    return "\n".join(f"- {a['description']}" for a in anomalies)


def recommend(state: AppState) -> AppState:
    anomalies = state["anomalies"]
    if not anomalies:
        return {**state, "recommendations": []}

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = PROMPT_PATH.read_text(encoding="utf-8").format(
        insights=_format_insights(state["insights"]),
        anomalies=_format_anomalies(anomalies),
    )

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2),
    )
    recommendations = json.loads(response.text)["recommendations"]

    return {**state, "recommendations": recommendations}
