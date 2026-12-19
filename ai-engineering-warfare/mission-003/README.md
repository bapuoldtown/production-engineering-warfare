# Mission 003 — Build an AI workload: Context → Ollama → Validation

**Dedicated to Shri Baba Khatushyam Ji 🙏 | 20 minutes per concept | Python + FastAPI + Ollama**

## Problem statement

A backend engineer asks, “Why is Kafka consumer group \`payments-cg\` lag increasing?” We have a **simulated** Kafka telemetry snapshot: 500 incoming messages/s, 200 processed/s, lag=1200, CPU=95%, plus hundreds of unrelated log records.

**Engineering objective:** select appropriate evidence, call an LLM for a human-readable incident analysis, measure inference behavior, and reject unsupported machine-readable assertions. **Do not** use an LLM for arithmetic: Python already establishes backlog is growing at **300 messages/s** if rates hold.

![Mission 003 end-to-end architecture](assets/complete-workload.svg)

## The 20-minute sub-lessons

| Concept | Simple explanation | How our API demonstrates it |
|---|---|---|
| Context engineering | Select relevant input like a task-specific ETL pipeline | \`minimal\` / \`focused\` / \`noisy\` evidence |
| Input tokens | Units the model processes before answering | \`prompt_eval_count\` |
| Token embedding + attention | Model transforms token IDs to vectors and mixes information among positions | Explained in SVG; no claim of tracing individual model heads |
| Prefill | Process input context and prepare K/V state | \`prompt_eval_duration\` |
| Autoregressive decode | Select output tokens sequentially, using previously generated tokens | \`eval_count\`, \`eval_duration\` |
| KV cache | Reuse attention keys and values to avoid recomputing prior state during decode | Concept explained; not directly measured by this API |
| Response validation | Reject malformed or contradicted incident claims | JSON Schema + Pydantic + domain checks |

### Key distinctions

- **Context** is all information currently available to the model: instructions, evidence, question and generated history.
- **Context window** is the model/server's maximum sequence capacity (here configured as \`num_ctx=8192\`).
- **Input tokens** are not the same as number of words.
- **Output tokens** are the generated sequence, including responses that may contain JSON structure.
- **TTFT** measured at the client includes waiting, model load, prefill, initial decode and network.
- **Prefill duration** is a separate server-reported metric.
- **KV cache is internal model state**; it is *not* Redis, not a response cache, and not a persistent record of conversation history.
- **JSON Schema validation does not prove a statement is true**. Deterministic domain checks cover just a subset of the task.

## What we actually build

\`POST /v1/analyze\` accepts:

\`\`\`json
{"question":"Why is payments-cg lag increasing?","context_mode":"focused","max_output_tokens":200}
\`\`\`

It returns \`status\` (passed or validation_failed), structured analysis, validation errors, and actual Ollama inference metrics.

### Run locally (WSL2)

Prerequisites: Ollama running with \`qwen2.5:latest\` (or set \`OLLAMA_MODEL\`), Python 3.10+, \`uv\`. No Kafka/PostgreSQL containers.

\`\`\`bash
ollama list
cd production-engineering-warfare/ai-engineering-warfare/mission-003
uv venv
uv pip install -r requirements.txt
uv run uvicorn workload_api:app --host 127.0.0.1 --port 8000
\`\`\`

If your \`requirements.txt\` is from the previous context experiment, update packages with:
\`\`\`bash
uv pip install "fastapi>=0.115,<1.0" "uvicorn>=0.30,<1.0" "pydantic>=2,<3" "httpx>=0.27,<1.0"
\`\`\`

In a second terminal:

\`\`\`bash
for mode in minimal focused noisy; do
  echo "=== $mode ==="
  curl -s -X POST http://127.0.0.1:8000/v1/analyze \
    -H 'Content-Type: application/json' \
    -d "{\"question\":\"Why is payments-cg lag increasing?\",\"context_mode\":\"$mode\",\"max_output_tokens\":200}" \
    | python -m json.tool
done
\`\`\`

**Note:** The API collects the model's streaming JSON internally and validates the complete result before returning. This is intentional: unvalidated partial JSON should not be treated as a verified incident conclusion. We will add a separate *provisional* streaming pathway later.

## Expected observations (not observed yet)

- **Minimal:** few input tokens; no legitimate numerical lag-growth assertion, because the prompt lacks verified rates.
- **Focused:** relevant evidence; valid result can report 300 messages/s backlog increase while declining to claim root cause.
- **Noisy:** higher input-token count; potentially higher prefill time, and quality must be checked instead of assumed.
- \`validation_failed\` is an acceptable safety outcome. Even \`passed\` is *not* proof the entire explanation is correct.

Do not compare cold first-request latency with warm-request latency. Run repeated warm trials and inspect model load and cache counts.

## Interview questions (3 minutes each)
1. **Why LLM rather than Python rules?** Python computes known metrics. LLM explains evidence and drafts hypotheses. No model needed for arithmetic.
2. **What is context engineering?** A task-aware evidence selection and assembly process with provenance and token budgets.
3. **Prefill vs decode?** Prefill processes prompt tokens; decode autoregressively generates output tokens.
4. **What affects TTFT?** Model loading, queueing, context length/prefill, first decoding and transport.
5. **Does KV caching mean the LLM memorizes previous conversations?** No. Temporary K/V tensors speed attention computation; state depends on serving setup.
6. **How can context be more accurate yet cheaper?** Filter noise, include verified facts, preserve relevant anomalies, then evaluate.
7. **What does JSON validation guarantee?** Shape and types. Domain invariants and source-grounding need additional checks.
8. **What if LLM returns unsupported causality?** Do not release a confirmed root cause; flag invalid, abstain, gather more evidence and re-evaluate.
9. **Why not stream final conclusions immediately?** Partial output is unvalidated. Separate provisional UI tokens from verified final statements.
10. **How to scale later?** Measure p95 latency, token throughput, context size, queueing; implement quotas/parallelism and appropriate model-serving capacity.

## Graduating this mission
- [ ] Explain each term without memorizing a definition
- [ ] Run all three context modes locally
- [ ] Record input/output tokens, prefill, decode and TTFT
- [ ] Observe and discuss a validation failure
- [ ] Answer two Staff-level interview questions
- [ ] Paste measured outputs into \`OBSERVATIONS.md\` (no fabricated benchmarks)

**Companion lab:** \`compare_context.py\` remains as an isolated streaming benchmark.

**Sources:** [Ollama generate API](https://docs.ollama.com/api/generate) · [Ollama context settings](https://docs.ollama.com/faq)

_हारे का सहारा, बाबा श्याम हमारा।_
