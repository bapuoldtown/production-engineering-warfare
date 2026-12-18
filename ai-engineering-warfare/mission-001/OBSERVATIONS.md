# Mission 001 — Evidence ledger

## Initial state
- **Code authored:** yes (FastAPI routes, read-only synthetic Kafka metrics, Ollama HTTP streaming, SSE metrics).
- **Python syntax check:** pending local validation on the learner's WSL2 machine.
- **End-to-end Ollama request:** pending.
- **Real Kafka connection:** intentionally not used.
- **Real PostgreSQL connection:** intentionally not used.

## Validation checklist
- [ ] `ollama list` includes `qwen2.5:latest`.
- [ ] FastAPI starts locally.
- [ ] Rules API reports `lag_change_per_second_if_rates_hold = 300`.
- [ ] LLM stream returns token events and a metrics event.
- [ ] Record TTFT and output-tokens/sec from three warm requests.
- [ ] Review whether any generated cause was incorrectly asserted as proven.
- [ ] Record errors and fixes, preserving exact command output.

## Results (fill from actual terminal output)
| Run | Rules latency ms | LLM TTFT s | LLM total s | Tokens/s | Grounded? |
|---|---:|---:|---:|---:|---|
| 1 | pending | pending | pending | pending | pending |
| 2 | pending | pending | pending | pending | pending |
| 3 | pending | pending | pending | pending | pending |

**Do not label illustrative metrics as measured outcomes.**
