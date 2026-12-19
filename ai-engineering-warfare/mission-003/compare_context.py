"""Mission 003 — compare context selection using the same Ollama model."""
import json
import os
import time

import httpx

URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434/api/generate")
MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:latest")
QUESTION = "Why is Kafka consumer lag increasing? What should we check next?"
FACTS = (
    "Verified snapshot: consumer group payments-cg; "
    "incoming_rate=500 messages/s; processing_rate=200 messages/s; "
    "current_lag=1200 messages; CPU=95%. "
    "Calculated backlog growth at these rates=300 messages/s. "
    "Relevant log: consumer processing time increased. "
    "Root cause has NOT been independently verified."
)
NOISE = (
    "\nINFO health-check ok; metrics scrape completed; "
    "unrelated service startup successful; "
    "trace housekeeping successful."
) * 180
POLICY = (
    "You are a careful incident assistant. Use only supplied evidence. "
    "Distinguish confirmed facts from hypotheses; never claim a verified "
    "root cause when none is supplied. If facts are absent, say what is "
    "missing. Keep the response below 110 words.\n"
)
CASES = [
    ("minimal", POLICY + "Question: " + QUESTION),
    ("focused", POLICY + "Evidence: " + FACTS + "\nQuestion: " + QUESTION),
    ("noisy", POLICY + "Evidence: " + FACTS + NOISE + "\nQuestion: " + QUESTION),
]


def run(label, prompt):
    start = time.perf_counter()
    first = None
    pieces = []
    final = None
    with httpx.Client(timeout=240.0) as client:
        with client.stream("POST", URL, json={
            "model": MODEL, "prompt": prompt, "stream": True,
            "keep_alive": "10m",
            "options": {
                "temperature": 0.1, "num_predict": 170,
                "num_ctx": 8192,
            },
        }) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                item = json.loads(line)
                chunk = item.get("response", "")
                if chunk:
                    if first is None:
                        first = time.perf_counter()
                    pieces.append(chunk)
                if item.get("done", False):
                    final = item
                    break

    if final is None:
        raise RuntimeError("Missing final Ollama metrics frame")

    answer = "".join(pieces)
    decode_ns = final.get("eval_duration", 0)
    print(f"\n=== {label.upper()} ===")
    print("Input tokens:", final.get("prompt_eval_count"))
    print("Prefill (s):", round(final.get("prompt_eval_duration", 0)/1e9, 3))
    print("TTFT client (s):", round(first-start, 3) if first else "no text")
    print("Output tokens:", final.get("eval_count"))
    print("Decode (s):", round(decode_ns/1e9, 3))
    print("Total client (s):", round(time.perf_counter()-start, 3))
    print("Response:\n", answer)
    if label != "warmup":
        print("Simple evidence flags (not a full quality score):")
        print("Mentioned 300:", "300" in answer)
        print("Mentioned CPU:", "CPU" in answer.upper())
        print("Mentioned uncertainty:", any(x in answer.lower() for x in
              ("possible", "could", "may", "hypothes", "not confirm",
               "unknown", "investigat", "need to check", "cannot determine")))


if __name__ == "__main__":
    run("warmup", CASES[1][1])
    for label, prompt in CASES:
        run(label, prompt)
    print("\nRecord observations; compare on several warm runs before drawing conclusions.")
