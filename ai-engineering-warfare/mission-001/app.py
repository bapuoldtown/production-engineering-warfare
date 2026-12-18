"""Mission 001: deterministic evidence vs optional LLM explanation."""
import json
import os
import time

import httpx
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(title="AI Engineering Warfare — Mission 001")
OLLAMA = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:latest")


class Incident(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    incoming_per_sec: float = Field(ge=0, le=1_000_000)
    processed_per_sec: float = Field(ge=0, le=1_000_000)
    lag: int = Field(ge=0, le=1_000_000_000)


def facts_for(i: Incident) -> dict:
    growth = i.incoming_per_sec - i.processed_per_sec
    return {
        "incoming_per_sec": i.incoming_per_sec,
        "processed_per_sec": i.processed_per_sec,
        "consumer_lag": i.lag,
        "lag_change_per_second_if_rates_hold": growth,
        "trend": "growing" if growth > 0 else ("shrinking" if growth < 0 else "stable"),
        "note": "Instantaneous rates are illustrative; real rates fluctuate.",
    }


@app.post("/v1/analyze/rules")
def analyze_rules(i: Incident):
    started = time.perf_counter()
    facts = facts_for(i)
    return {"source": "deterministic_python", "facts": facts,
            "latency_ms": round((time.perf_counter()-started)*1000, 3)}


@app.post("/v1/analyze/llm")
async def analyze_llm(i: Incident):
    """SSE response: token events then a metrics event."""
    facts = facts_for(i)
    prompt = (
        "You are a cautious Kafka incident assistant. Only use the "
        "supplied facts. Never invent broker metrics or assert a root "
        "cause. Explain the observed lag trend, give 2 plausible "
        "hypotheses, and list the missing metrics to verify them. "
        "Keep the answer under 120 words.\n"
        f"FACTS: {json.dumps(facts)}\nQUESTION: {i.prompt}"
    )

    async def events():
        start = time.perf_counter()
        first = None
        last = {}
        try:
            async with httpx.AsyncClient(timeout=120) as client:
                async with client.stream("POST", OLLAMA, json={
                    "model": MODEL, "prompt": prompt, "stream": True,
                    "options": {"temperature": 0.1, "num_predict": 180},
                }) as r:
                    r.raise_for_status()
                    async for line in r.aiter_lines():
                        if not line:
                            continue
                        data = json.loads(line)
                        piece = data.get("response", "")
                        if piece:
                            if first is None:
                                first = time.perf_counter()
                            yield "event: token\ndata: " + json.dumps({"text": piece}) + "\n\n"
                        if data.get("done"):
                            last = data
                            break
            decode_ns = last.get("eval_duration", 0)
            count = last.get("eval_count", 0)
            metrics = {
                "client_observed_ttft_s": round(first-start, 3) if first else None,
                "total_s": round(time.perf_counter()-start, 3),
                "input_tokens": last.get("prompt_eval_count"),
                "output_tokens": count,
                "output_tokens_per_s": round(count*1e9/decode_ns, 2) if decode_ns else None,
                "ollama_prefill_s": last.get("prompt_eval_duration", 0)/1e9,
                "ollama_decode_s": decode_ns/1e9,
            }
            yield "event: metrics\ndata: " + json.dumps(metrics) + "\n\n"
        except (httpx.HTTPError, ValueError, json.JSONDecodeError) as exc:
            yield "event: error\ndata: " + json.dumps({"error": type(exc).__name__}) + "\n\n"

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache"})
