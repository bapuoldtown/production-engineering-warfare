"""Compare short vs long prompts using Ollama streaming and measured TTFT."""
import json
import os
import time
import httpx

URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:latest")

facts = (
    "Kafka incoming_rate=500 messages/s; processed_rate=200 messages/s; "
    "current_consumer_lag=1200 messages. The measured backlog growth "
    "at these rates is 300 messages/s. There is no evidence yet "
    "about CPU utilization, partition skew, GC pauses, or broker failures. "
)
instruction = (
    "Explain only the observed lag trend, state two possible but unverified "
    "causes, and name the metrics needed to validate them. Under 90 words.\n"
)
short = instruction + facts
long = instruction + facts * 16

def run(label, prompt):
    started = time.perf_counter()
    first = None
    completed = None
    with httpx.Client(timeout=180) as client:
        with client.stream("POST", URL, json={
            "model": MODEL,
            "prompt": prompt,
            "stream": True,
            "keep_alive": "10m",
            "options": {"temperature": 0.1, "num_predict": 120},
        }) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                payload = json.loads(line)
                if payload.get("response") and first is None:
                    first = time.perf_counter()
                if payload.get("done"):
                    completed = payload
                    break
    duration = time.perf_counter() - started
    if completed is None:
        raise RuntimeError("Ollama did not send a final event")
    n = completed.get("eval_count", 0)
    ns = completed.get("eval_duration", 0)
    print(f"\n{label}")
    print("client_ttft_s:", round(first-started, 3) if first else None)
    print("client_total_s:", round(duration, 3))
    print("input_tokens:", completed.get("prompt_eval_count"))
    print("prefill_s:", round(completed.get("prompt_eval_duration", 0)/1e9, 3))
    print("output_tokens:", n)
    print("decode_s:", round(ns/1e9, 3))
    print("decode_tokens_per_s:", round(n*1e9/ns, 2) if ns else None)

if __name__ == "__main__":
    # First request may include cold-load overhead.
    run("Warmup (do not compare)", short)
    run("Short prompt", short)
    run("Long prompt", long)
    print("\nCompare measured results; do not infer correctness from speed.")
