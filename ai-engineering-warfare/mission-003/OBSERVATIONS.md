# Mission 003 — Evidence ledger

## Implementation status
- Published: FastAPI endpoint \`POST /v1/analyze\`, minimal/focused/noisy synthetic context, structured Ollama response, JSON Schema and Pydantic validation, domain guards, inference metrics, SVG architecture.
- No real Kafka/PostgreSQL access; telemetry is a hardcoded educational example.
- Ollama integration and response quality remain **unverified on the learner's computer**.

## Offline checks
\`\`\`bash
uv run pytest -q test_workload.py
\`\`\`

## Actual results — pending
| Context | Input tokens | TTFT (s) | Prefill (s) | Output tokens | Decode (s) | Validation |
|---|---:|---:|---:|---:|---:|---|
| Minimal | pending | pending | pending | pending | pending | pending |
| Focused | pending | pending | pending | pending | pending | pending |
| Noisy | pending | pending | pending | pending | pending | pending |

## Investigation notes to record
- Model name + tag:
- CPU/GPU device:
- Ollama version:
- Context window (\`num_ctx\`):
- Model load duration:
- Cached token count if returned:
- Exact response/validation errors:
- Was output truncated due to \`num_predict\`?
- Did shorter context preserve necessary evidence?

## Caution
- \`status=passed\` means only **limited automated invariants** passed, not that the answer is definitively correct.
- Model-generated hypotheses can still be unsupported.
- Pre-fill and decoding durations are reported by Ollama; observed client TTFT includes other time.
- KV-cache memory and hit rate are not directly measured here.
