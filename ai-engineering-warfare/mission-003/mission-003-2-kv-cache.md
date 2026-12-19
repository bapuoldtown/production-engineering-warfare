# Mission 003.2 — KV Cache: Faster Decode, More Memory

**Dedicated to Baba Khatushyam Ji 🙏 · 20-minute concept**

## Problem
Our FastAPI endpoint sends a 5,000-token prompt to Ollama, then requests 200 generated tokens. Does the decoder need to recompute every earlier attention key/value on each step?

## Mental model
- **Prefill:** process the prompt positions, compute internal representations, store per-layer attention Keys and Values.
- **Decode:** for each new position, compute its Query, Key, Value; attend to cached earlier Keys/Values, append the new K/V to cache, predict/select the next token.
- **What is cached:** numerical tensors inside attention layers, **not** raw token text, final answers, Redis results or permanent memory.
- **Why it helps:** eliminates repeated projection/representation work for earlier positions during autoregressive decoding.
- **What it costs:** cache memory increases with sequence length, number of active sequences and model configuration.
- **What it doesn't guarantee:** factual correctness, low TTFT, unchanged latency under concurrency, or persistence across API calls.

## Diagram
```text
Prompt [5,000 tokens]
       |
       v
Prefill -> attention K/V state in memory
       |
       v
Decode #1: Query against earlier K/V -> generate token A -> extend cache
Decode #2: Query against earlier K/V + A -> generate token B -> extend cache
Decode #3: Query against earlier K/V + A,B -> generate token C ...
       |
       v
Response + metrics
```

## Approximate memory calculation
Standard full-size multi-head attention KV-cache elements:

`2 * layers * kv_heads * head_dim * cached_tokens * bytes_per_element`

Multiply by concurrent sequences if all have the same length/configuration. Grouped-query attention uses fewer KV heads than query heads. This formula deliberately excludes allocator overhead, block fragmentation, other activations and weights.

Example (illustrative, not tied to Qwen):
32 layers, 8 KV heads, head dimension 128, 8,000 cached tokens, 2 bytes/element:
`2 * 32 * 8 * 128 * 8000 * 2 = 1,048,576,000 bytes ~ 1000 MiB`
At 10 simultaneous requests ~9.77 GiB of KV tensors, before overhead.

## Reproducible zero-dependency calculator
```bash
python kv_memory.py --tokens 8000 --requests 10 --layers 32 --kv-heads 8 --head-dim 128 --bytes-per-element 2
```

## How this relates to the Ollama API
`prompt_eval_duration` measures prompt processing; `eval_duration` measures generation. Ollama's basic /api/generate response **does not expose a per-request KV-cache hit rate or memory size**. You can measure effect of input/output length but **cannot establish KV caching speedups solely from these metrics**.

## Interview questions
1. **KV cache vs response cache?** KV cache stores attention tensors for token reuse inside inference; response cache stores completed output.
2. **KV cache vs RAG?** RAG retrieves external task evidence; KV cache accelerates internal attention during decoding.
3. **Why can memory grow as concurrency grows?** Each active sequence needs attention state, subject to engine-sharing and eviction policy.
4. **Why can TTFT stay high despite KV caching?** New prompt prefill, queueing, load, network and first-token computation still occur.
5. **How to reduce KV pressure?** Limit context length and concurrent requests, select model with fewer KV heads/GQA, use supported cache quantization or memory-efficient serving; benchmark quality/performance.
6. **Does KV cache validate Kafka evidence?** No — correctness needs source validation, deterministic checks and evals.

## Follow-up
Run the context-engineering API from Mission 003 and measure TTFT/input/output tokens. This is inference measurement, **not** a direct KV-cache benchmark.

**Evidence status:** educational diagram and formula documented; no measured inference or GPU memory results claimed.
