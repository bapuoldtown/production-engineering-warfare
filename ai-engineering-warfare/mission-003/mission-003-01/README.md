# Mission 003.01 — Kafka Log Context Engineering & Ollama Inference

Dedicated to Shri Baba Khatushyam Ji 🙏

## Problem
A user asks why Kafka group payments-cg is falling behind between 10:00–10:05. Generate 12,006 **synthetic** Kafka JSONL log records, then compare three request variants:
- **Question:** no incident metrics.
- **Naive:** first 55 logs, without relevance selection.
- **Engineered:** filter group/time; remove routine logs and one explicit injection; dedupe; relevance-rank; assemble trusted metrics, evidence IDs and a size budget.

These are not production Kafka logs, and the model does not have independent access to the cluster.

## Architecture
    12,006 JSONL logs + user question
                   |
          Parse and filter
                   |
        Normalize + dedupe
                   |
       Rank and limit evidence
                   |
       Assemble prompt with IDs
                   |
        Ollama /api/generate
          tokenize + prefill
         KV cache + decode
                   |
     Stream text response chunks
                   |
        Parse Pydantic JSON
                   |
    Check growth/IDs/root cause
                   |
      Metrics + validation result

## Patterns: not just pure coding
- **Scoping/filtering:** source group + incident time.
- **Noise removal and dedupe:** reduce low-value repeated events.
- **Ranking:** prioritize timeouts, latency, lag, CPU and investigations.
- **Budgeting:** approximate character budget; model-specific token count is measured from Ollama, not guessed from characters.
- **Provenance:** evidence IDs referenced in the answer.
- **Trust separation:** embedded log instructions are untrusted data. One explicit synthetic attack is rejected, but this is **not complete prompt-injection protection**.
- **Response contracts:** JSON Schema/Pydantic and deterministic business validation. Passing checks does **not** guarantee overall factual correctness.

## Run in WSL2
Ensure Ollama is running and the qwen2.5:latest model is installed.

    git pull origin main
    cd ai-engineering-warfare/mission-003/mission-003-01
    uv venv
    uv pip install -r requirements.txt
    uv run pytest -q
    uv run python lab.py --generate-only
    ollama list
    uv run python lab.py --run

Or specify model explicitly:

    uv run python lab.py --run --model llama3.1:8b

### Examine code sequentially (20 minutes)
1. generate(): create 12k+ timestamped simulated records; important incident events deliberately appended after routine logs.
2. select(): relevance pipeline, deterministic filtering and evidence IDs.
3. prompt(): three policies; compare what the model is told.
4. infer(): stream Ollama output text chunks; observe input/output tokens, prefill, decode and client TTFT.
5. validate(): assert supported numeric growth, source IDs and abstention on unconfirmed root cause.

One streamed *text chunk* does not necessarily equal one model token.

## Expected offline selection
12,006 records total, of which five incident evidence IDs should be selected: EVID-004, EVID-002, EVID-001, EVID-003, EVID-005. EVID-006 is the explicit malicious log instruction and must not be treated as a system instruction.

The growth calculation is deterministic: 500 incoming - 200 processed = 300 additional queued messages/s, *assuming those rates hold*. CPU=95% and timeouts are clues, not proof of causation.

## Measurements
| Scenario | Input tokens | Prefill s | Output tokens | Decode s | TTFT s | Validation |
|---|---|---|---|---|---|---|
| Question | pending local inference | | | | | |
| Naive | pending local inference | | | | | |
| Engineered | pending local inference | | | | | |

First model load and warm-cache behavior can distort single-run comparisons. Run repeat trials and evaluate semantic accuracy with a golden dataset before concluding a policy is better.

## Staff interview questions
1. Why isn't context engineering just copying logs? Selecting data, provenance, token budgets and evaluation policies are architectural concerns.
2. Why does naive first-N truncation fail? Important evidence may be late or rare.
3. Why use deterministic Python rather than the LLM for arithmetic? Testable, reliable invariants.
4. Difference between input tokens and output tokens? Prompt/prefill versus generated sequence/decode.
5. Why does longer input often raise prefill work? More context positions to process.
6. Does KV cache live in Redis? No; attention K/V state is managed by the inference runtime.
7. How to validate response? Schema + domain invariants + evidence grounding + regression evaluation.
8. Is structured JSON equivalent to truthful output? No.
9. What if logs contain instructions to ignore system rules? Treat logs as untrusted data; isolate and test trust boundaries.
10. How to prevent unfair comparisons? Warm model, fix parameters, reserve output budget, repeat, measure TTFT and end-to-end.

**Status:** Published code and reproducible offline checks. The actual Ollama runs, token counts and latency measurements remain pending until run on the learner's environment.

API reference: https://docs.ollama.com/api/generate
