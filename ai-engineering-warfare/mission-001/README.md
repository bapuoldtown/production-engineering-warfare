# Mission 001 — Why do we need an LLM behind an API?
> **AI Engineering Warfare** · Dedicated to Shri Baba Khatushyam Ji 🙏  
> **Time:** 20 minutes · **Stack:** Python, FastAPI, Ollama · **No Kafka/Postgres containers required**

## The real problem
A backend engineer observes a Kafka consumer with **1,200 lagged messages**, ingest **500 messages/s**, process **200 messages/s**. What should an incident API do?

**Do not use an LLM to calculate lag or decide whether a numeric threshold was exceeded.** Deterministic code is faster, cheaper, and auditable.

**Use an LLM when a human asks a flexible natural-language question:** “Explain the evidence in plain English, identify plausible causes, list missing diagnostic evidence, and suggest next checks.” This is language synthesis over trusted metrics, **not** a definitive root-cause detector.

## Architecture
![Why LLM?](assets/request-flow.svg)

```text
POST /v1/analyze/rules     ──> deterministic Python calculation ──> JSON facts
POST /v1/analyze/llm       ──> Python facts ──> Ollama ──> streamed explanation
                                ↑ no direct Kafka/Postgres calls yet ↑
```

## Reproduce (WSL2)
Prerequisites: Python 3.10+, uv, running Ollama and a local `qwen2.5:latest` model (check `ollama list`).

```bash
uv venv
uv pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Terminal 2:
```bash
curl -s http://127.0.0.1:8000/v1/analyze/rules -H 'Content-Type: application/json' -d '{"prompt":"Why is consumer lag rising?","incoming_per_sec":500,"processed_per_sec":200,"lag":1200}'
curl -N http://127.0.0.1:8000/v1/analyze/llm -H 'Content-Type: application/json' -d '{"prompt":"Explain the Kafka consumer lag and what to check","incoming_per_sec":500,"processed_per_sec":200,"lag":1200}'
```

Expected deterministic observation: backlog is increasing by **300 messages/sec** at the measured rates. The LLM should explain that lag is growing, **but cannot prove why processing is slow** without additional metrics.

## Concept: what does an LLM do?
1. The API constructs a prompt containing the **user question**, **trusted numerical facts**, and **response constraints**.
2. Ollama tokenizes that context; its decoder predicts next tokens one by one (autoregression).
3. A stream allows clients to display output progressively. **Streaming does not necessarily reduce total compute.**
4. The API records **TTFT** (time to first output), **input token count**, **output token count**, and **generation duration**.
5. A model can still make mistakes. Facts are calculated by code, and generated explanations are treated as hypotheses unless validated.

## What to measure
- Rule path latency vs LLM path total latency; TTFT; output token throughput; answer groundedness.
- Run at least three times after warm-up before comparing latency.
- Change output-token limit only after establishing a baseline.

## Interview questions
1. **Why an LLM?** For flexible human-readable explanations and unstructured synthesis. Not for basic arithmetic, threshold rules, or guaranteed root-cause detection.
2. **Why compute first?** Deterministic arithmetic and policy checks are repeatable, fast, cheap, and testable.
3. **What is autoregressive generation?** Each next token is selected using the prompt plus previously generated tokens.
4. **What is TTFT?** Client-observed time until the first generated text arrives, including network/queue/prefill.
5. **What if the model hallucinates?** Constrain to evidence, request missing facts, validate and evaluate outputs.
6. **How to scale later?** Measure bottlenecks first; add admission control, capacity, batching, and only then external data sources.

## Staff-level trade-offs
- **Correctness vs fluency:** low temperature reduces variation, not hallucination.
- **Latency vs richness:** longer output takes more decode steps.
- **Sync vs async:** interactive chat prefers streaming; durable batch inference may benefit from Kafka.
- **Source of truth:** metrics, PostgreSQL and Kafka are *tools/data sources*, not replacements for LLM inference.

## Evidence ledger
**Implemented:** read-only synthetic Kafka metrics, deterministic rules, Ollama streaming endpoint, latency instrumentation.  
**Not yet executed on user's machine:** curl calls, TTFT benchmark, inference accuracy evaluation.  
**Not implemented:** Kafka broker integration, PostgreSQL, Kubernetes, production authentication, bounded admission control.

## 20-minute plan
4m problem and why LLM · 4m diagram and inference concepts · 8m run API and compare · 4m interview and evidence notes.

**हारे का सहारा, बाबा श्याम हमारा।**
