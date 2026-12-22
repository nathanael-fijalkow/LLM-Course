"""Grader of exercise 1. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run


def make(m, window=None, seed=0):
    torch.manual_seed(seed)
    cfg = m.Config(vocab_size=17, d_model=24, n_layers=2, n_heads=4, n_kv_heads=2, window=window)
    return m.Model(cfg).double().eval()


def reference_attention(m, attn, x):
    """Full attention over the whole sequence, without any cache."""
    cfg, (B, T, _) = attn.cfg, x.shape
    q = attn.q_proj(x).view(B, T, cfg.n_heads, attn.d_head).transpose(1, 2)
    k, v = (p(x).view(B, T, cfg.n_kv_heads, attn.d_head).transpose(1, 2) for p in (attn.k_proj, attn.v_proj))
    pos = torch.arange(T)
    q, k = m.rope(q, pos), m.rope(k, pos)
    r = cfg.n_heads // cfg.n_kv_heads
    mask = pos[:, None] >= pos[None, :]
    if cfg.window is not None:
        mask &= pos[:, None] - pos[None, :] < cfg.window
    out = F.scaled_dot_product_attention(q, k.repeat_interleave(r, 1), v.repeat_interleave(r, 1), attn_mask=mask)
    return attn.o_proj(out.transpose(1, 2).reshape(B, T, -1))


@torch.no_grad()
def check_attention(m, window):
    model = make(m, window)
    attn = model.blocks[0].attn
    x = torch.randn(2, 9, 24, dtype=torch.float64)
    out, _ = attn(x)
    assert out.shape == x.shape, f"output shape {tuple(out.shape)}, expected {tuple(x.shape)}"
    assert torch.allclose(out, reference_attention(m, attn, x)), (
        "attention without a cache differs from the reference: check the causal mask, the window "
        "(a token sees `window` tokens, itself included), RoPE, the scaling and how k and v are repeated")


@torch.no_grad()
def check_chunks(m, window, chunk_sizes):
    model = make(m, window)
    ids = torch.randint(17, (2, sum(chunk_sizes)))
    full, _ = model(ids)
    caches, outputs, start = None, [], 0
    for size in chunk_sizes:
        logits, caches = model(ids[:, start:start + size], caches)
        outputs.append(logits)
        start += size
    assert torch.allclose(torch.cat(outputs, 1), full), (
        f"feeding chunks of sizes {chunk_sizes} with a cache differs from one full pass: check the positions "
        "given to RoPE for the new tokens, and the mask between new queries and all the keys")
    cache = caches[0]
    kept = start if window is None else min(start, window - 1)
    expected = (2, 2, kept, 6)
    assert tuple(cache.keys.shape) == expected and tuple(cache.values.shape) == expected, (
        f"cache of shape {tuple(cache.keys.shape)}, expected {expected}: store one copy per key/value head, "
        "and with a window only what a later token can still see")
    assert cache.seen == start, f"cache.seen is {cache.seen}, expected {start}"


@torch.no_grad()
def check_generate(m, window):
    model = make(m, window, seed=3)
    prompt = torch.tensor([[1, 2, 3, 4], [5, 6, 7, 8]])
    expected = prompt
    for _ in range(7):
        expected = torch.cat([expected, model(expected)[0][:, -1:].argmax(-1)], 1)
    lengths = []
    handle = model.embed.register_forward_hook(lambda mod, inp, out: lengths.append(inp[0].shape[1]))
    out = m.generate(model, prompt, 7)
    handle.remove()
    assert torch.equal(out, expected), "greedy decoding gives other tokens than decoding without a cache"
    assert lengths == [4] + [1] * 6, (
        f"the model was called on {lengths} tokens; expected the prompt once, then one token per step")


def check_bytes(m):
    cfg = m.Config(d_model=4096, n_layers=32, n_heads=32, n_kv_heads=8)
    got = m.cache_bytes(cfg, 8192)
    assert got == 2 * 32 * 8 * 128 * 8192 * 2, f"got {got} for Llama 3 8B and 8,192 tokens in 16 bits"
    cfg.window = 1025
    got = m.cache_bytes(cfg, 8192, batch=3, bytes_per_number=4)
    assert got == 2 * 32 * 8 * 128 * 1024 * 3 * 4, "with window w, only the last w - 1 tokens are kept"


run(__file__, [
    ("grouped-query attention, full sequence", lambda m: check_attention(m, None)),
    ("sliding window attention, full sequence", lambda m: check_attention(m, 3)),
    ("KV cache: prompt, then one token at a time", lambda m: check_chunks(m, None, [5, 1, 1, 1])),
    ("KV cache: chunks of several tokens", lambda m: check_chunks(m, None, [3, 4, 2])),
    ("KV cache with a sliding window", lambda m: check_chunks(m, 4, [5, 1, 3, 1, 1])),
    ("greedy generation with the cache", lambda m: check_generate(m, None)),
    ("greedy generation with cache and window", lambda m: check_generate(m, 4)),
    ("memory of the cache", check_bytes),
])
