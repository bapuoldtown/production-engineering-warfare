# Mission 003 — Context Engineering: Quality, Tokens, Prefill

**20-minute lab — Dedicated to Shri Baba Khatushyam Ji 🙏**

## Problem
A Kafka consumer group has 1,200 lagged messages. Incoming rate=500/s, processing rate=200/s, CPU=95%. The question is: “Why is lag increasing, and what should we check?”

An LLM can write a human-readable analysis, but must not invent a root cause. We compare three context policies:
1. **Minimal:** question only.
2. **Focused:** trusted metrics and a relevant log.
3. **Noisy:** same trusted facts plus lots of irrelevant/repeated log events.

![Context policy visual](assets/context-engineering.svg)

## Why we need an LLM here
Python should calculate the backlog increase **500−200=300 messages/s** exactly. The LLM is used to **explain** evidence, propose unverified hypotheses, and identify the next diagnostic checks. It is not the source of truth.

## Run locally
Requires Python 3.10+, running Ollama with `qwen2.5:latest`. No Kafka or PostgreSQL containers.

```bash
ollama list
uv venv
uv pip install -r requirements.txt
uv run python compare_context.py
```

Optional:
```bash
OLLAMA_MODEL=llama3.1:8b uv run python compare_context.py
```

The script makes a warm-up request, then runs **minimal, focused, noisy** with the same temperature and output-token cap. It prints Ollama-measured input-token count and prefill duration, observed HTTP TTFT, output-token count, decode duration and answer text. It also checks a few **simple evidence statements**; those checks are **not** a complete evaluation of factual accuracy.

## Key ideas (5 minutes)
- **Token:** model-specific unit of text; input and generated output are token sequences.
- **Context:** instructions, user question, selected facts, and previous conversation available for this prediction.
- **Context engineering:** application-side selection, formatting, filtering, relevance, provenance and budgeting of that information.
- **Prefill:** model processes input tokens and prepares computation for first generated token.
- **Decode:** generates output tokens autoregressively, one generation step at a time.

## What to observe (7 minutes)
| Metric | Why |
|---|---|
| `prompt_eval_count` | How many input tokens the model processed |
| `prompt_eval_duration` | Ollama-reported prompt processing time |
| Client TTFT | Delay until first streamed text; also includes scheduling/load/transport |
| `eval_count`, `eval_duration` | Output volume and decode performance |
| Grounding checks | Whether generated text includes supplied metrics and avoids unsupported certainty |

**Important limitations:** one sample per scenario does not establish p95 or causation; model loading, caching and OS scheduling affect timing. Outputs are not known until you run this on your machine.

## Staff interview checks (3 minutes)
1. Why not send all logs? Relevant evidence may be buried; more tokens increase prefill work and KV cache memory.
2. Why not use an LLM for numeric lag? Deterministic calculation is cheaper, testable and more reliable.
3. How do you evaluate context quality? Answer accuracy/faithfulness, source coverage, abstention, latency and token cost on a fixed golden set.
4. What if 100k lines exceed the context window? Filter, aggregate, retrieve relevant chunks, reserve output budget, preserve source references.
5. Does a shorter prompt always mean a better answer? No; missing vital evidence can hurt quality.

## Observed vs expected
- **Authored:** experiment and diagrams.
- **Pending:** local Ollama execution and measured results.
- **Not included:** real Kafka integrations, deployment, production auth, statistically significant benchmarking.
