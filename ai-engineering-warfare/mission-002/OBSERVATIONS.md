# Mission 002 — Evidence Ledger
All rows remain **pending** until the learner runs `benchmark.py` against a real Ollama model.

| Experiment | Input tokens | TTFT (s) | Prefill (s) | Output tokens | Decode (s) | Output tokens/s |
|---|---:|---:|---:|---:|---:|---:|
| Warmup | pending | pending | pending | pending | pending | pending |
| Short context | pending | pending | pending | pending | pending | pending |
| Long context | pending | pending | pending | pending | pending | pending |

## Interpretation checklist
- [ ] Input-token counts reported by model differ between prompts.
- [ ] Note cold/warm model loading.
- [ ] Compare *measured* TTFT with model-reported prefill duration.
- [ ] Observe whether answer stays grounded (not proof from attention alone).
- [ ] Record CPU/GPU/hardware and errors.
