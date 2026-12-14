"""Nœud 3: Analyse Prédictive ."""

from state import AppState
import json
from pydantic import BaseModel

from google import genai
from google.genai import types

import os
from pathlib import Path

PROMPT_PATH = Path("prompts/predictive_analysis.txt")

def _trend_analysis(values: list[float]) -> str:
    if len(values) < 2:
        return "stable"
    
    first = values[0]
    last = values[-1]

    if first == 0:
        return "stable"
    
    variation = (last - first) / first

    if variation > 0.1:
        return "increasing"
    if variation < -0.1:
        return "decreasing"
    return "stable"

def _summarize(values: list[float]) -> dict:

    if not values:
        return {"min": 0, "max": 0, "avg": 0}
    
    return {
        "min": min(values),
        "max": max(values),
        "avg": sum(values) / len(values)
    }
class FailureRisk(BaseModel):
    cpu_risk: str
    memory_risk: str
    latency_risk: str

class PredictiveAnalysis(BaseModel):
    cpu_trend: str
    memory_trend: str
    latency_trend: str
    failure_risk: FailureRisk

def predict(state: AppState) -> AppState:
    logs = sorted(state["validated_logs"], key=lambda x: x["timestamp"])

    cpu_values = [log["cpu_usage"] for log in logs]
    memory_values = [log["memory_usage"] for log in logs]
    latency_values = [log["latency_ms"] for log in logs]

    trends = {
        "cpu_trend": _trend_analysis(cpu_values),
        "memory_trend": _trend_analysis(memory_values),
        "latency_trend": _trend_analysis(latency_values),
    }

    stats = {
        "cpu": _summarize(cpu_values),
        "memory": _summarize(memory_values),
        "latency": _summarize(latency_values),
    }

    predictive_analysis = PredictiveAnalysis(**trends, failure_risk=FailureRisk(**{
        "cpu_risk": "high" if stats["cpu"]["avg"] > 80 else "low",
        "memory_risk": "high" if stats["memory"]["avg"] > 80 else "low",
        "latency_risk": "high" if stats["latency"]["avg"] > 100 else "low"
    }))

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = PROMPT_PATH.read_text(encoding="utf-8").format(
        trends=json.dumps(trends,ensure_ascii=False),
        stats=json.dumps(stats,ensure_ascii=False),
        n=len(logs)
    )

    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0),
    )

    llm_analysis = json.loads(response.text)
    predictive_analysis = {**trends, **llm_analysis}

    return {**state, "predictive_analysis": predictive_analysis}