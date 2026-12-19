# Mission 002 — From Kafka prompt to first LLM token (20 minutes)
**Dedicated to Shri Baba Khatushyam Ji** 🙏

## The problem
Our FastAPI incident assistant sends the following information to Ollama:
- Incoming Kafka messages: 500/s
- Processed messages: 200/s
- Lag: 1,200
- User asks: “Why is lag increasing? Suggest the next checks.”

**We already calculate +300 backlog messages/s in Python.** Now we want to understand how the LLM consumes these facts, generates an explanation, and why its response may be slow.

![Visual request path](assets/prompt-to-token.svg)

## Concept in plain English (5 min)
1. **Tokenization:** Ollama's model tokenizer converts the prompt into token IDs; token boundaries are model dependent.
2. **Embeddings:** The LLM maps those IDs to internal numerical vectors with position information.
3. **Self-attention:** Transformer layers combine information across positions. Different heads can learn to relate *lag* to *processed rate* and *incoming rate*. This is a conceptual example; we do **not** observe individual attention-head decisions in this lab.
4. **Prefill:** Ollama processes the input prompt and prepares model state, including attention KV cache, to predict the first output token.
5. **Autoregressive decode:** The model predicts and selects a token, appends it to the response context, then generates the next token, repeating until stopping.
6. **Streaming:** The API forwards text chunks as they arrive; *faster first visible text* does not mean less overall compute.

### Important misconception
Self-attention is not a web search, a PostgreSQL query, or an independent verification system. It helps the model use the provided context. Factual correctness still requires reliable evidence and evaluations.

## Run (8 min)
Requires running Ollama and `qwen2.5:latest`, Python 3.10+, `uv`. No Kafka/PostgreSQL containers required.

```bash
ollama list
uv venv
uv pip install -r requirements.txt
uv run python benchmark.py
```

The script benchmarks the **same model and sampling settings** with:
- Short Kafka context
- Longer repeated Kafka context

It reports:
- **Observed TTFT** measured at the HTTP client until first nonempty text chunk
- Ollama `prompt_eval_count` (input tokens)
- Ollama `prompt_eval_duration` (prefill processing)
- Ollama `eval_count` (generated tokens)
- Ollama `eval_duration` (decode processing)
- Client total time and decode tokens/s

Do not assume the longer prompt will always have a proportionally larger TTFT; warm caches, model loading, CPU scheduling and hardware matter.

## How to interpret the output
| Observation | Likely investigation |
|---|---|
| Long TTFT, small decode time | Model load, waiting/queueing, prompt prefill, network |
| Short TTFT, long total time | Decode speed, response length |
| Output has fabricated Kafka facts | Prompt grounding, tool evidence, evals; temperature alone is insufficient |
| More output tokens cause longer time | Autoregressive decode requires sequential generation steps |

## Staff interview defence (5 min)
1. **Why use LLM here?** A flexible human-readable interpretation of trustworthy telemetry; not to calculate lag or guarantee root cause.
2. **What does attention do?** Enables contextual interactions among prompt tokens; it does not prove factual accuracy.
3. **What is prefill vs decode?** Prefill processes the supplied prompt, decode progressively produces output tokens.
4. **How is TTFT different from prefill duration?** TTFT is client-observed and includes scheduling, model loading and transport; Ollama prefill duration is model-server-reported.
5. **Why stream?** Improve perceived responsiveness, not necessarily total inference throughput.
6. **How would you improve a slow endpoint?** Measure prompt length, queueing, prefill, output length and decode tokens/s before changing API replicas.

## Evidence status
- Authored: benchmark, architecture SVG, interview notes.
- Pending learner-run results: Ollama measurements, hardware info, warm-vs-cold comparison.
- Deliberately excluded: real Kafka or PostgreSQL access; GPU/KV-cache internals benchmarking.

**Next mission:** Change output length and observe decode latency vs TTFT; introduce KV cache only after this distinction is clear.

हारे का सहारा, बाबा श्याम हमारा।
