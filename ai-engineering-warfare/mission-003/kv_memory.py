"""KV cache capacity estimate; does NOT inspect Ollama memory."""
import argparse

p = argparse.ArgumentParser()
p.add_argument("--tokens", type=int, default=8000)
p.add_argument("--requests", type=int, default=10)
p.add_argument("--layers", type=int, default=32)
p.add_argument("--kv-heads", type=int, default=8)
p.add_argument("--head-dim", type=int, default=128)
p.add_argument("--bytes-per-element", type=int, default=2)
a = p.parse_args()

per_request = (2 * a.layers * a.kv_heads * a.head_dim
               * a.tokens * a.bytes_per_element)
print(f"Estimated KV cache per request: {per_request / 1024**3:.3f} GiB")
print(f"Estimated KV cache total: {a.requests * per_request / 1024**3:.3f} GiB")
print("Excludes model weights, runtime overhead, allocator fragmentation.")
