"""Exercise 1: grouped-query attention with a KV cache and a sliding window."""
from dataclasses import dataclass

import torch
import torch.nn as nn


@dataclass
class Config:
    vocab_size: int = 32
    d_model: int = 32
    n_layers: int = 2
    n_heads: int = 4
    n_kv_heads: int = 2          # n_heads // n_kv_heads query heads share one key/value head
    window: int | None = None    # a token sees the last `window` tokens, itself included (None: all)


def rope(x, positions, base=10000.0):
    """Rotary embedding (as in the lab of Part 2). x: (batch, heads, T, d_head), positions: (T,)."""
    half = x.shape[-1] // 2
    freqs = base ** (-torch.arange(half, dtype=x.dtype) / half)
    angles = positions.to(x.dtype)[:, None] * freqs                  # (T, half)
    cos, sin = angles.cos(), angles.sin()
    a, b = x[..., :half], x[..., half:]
    return torch.cat([a * cos - b * sin, a * sin + b * cos], dim=-1)


@dataclass
class LayerCache:
    """Keys and values of the past tokens. With a window w, keep at most w - 1 tokens: the next token sees
    itself and the w - 1 tokens before it."""
    keys: torch.Tensor           # (batch, n_kv_heads, T_kept, d_head), already rotated
    values: torch.Tensor         # (batch, n_kv_heads, T_kept, d_head)
    seen: int                    # number of tokens processed so far, evicted ones included


class Attention(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.d_head = cfg.d_model // cfg.n_heads
        self.q_proj = nn.Linear(cfg.d_model, cfg.n_heads * self.d_head, bias=False)
        self.k_proj = nn.Linear(cfg.d_model, cfg.n_kv_heads * self.d_head, bias=False)
        self.v_proj = nn.Linear(cfg.d_model, cfg.n_kv_heads * self.d_head, bias=False)
        self.o_proj = nn.Linear(cfg.d_model, cfg.d_model, bias=False)

    def forward(self, x, cache=None):
        """x: (batch, T, d_model), the T new tokens. cache: the LayerCache of the previous tokens, or None.

        Returns (output of shape (batch, T, d_model), new LayerCache). With a window w, the new cache keeps
        only the last w - 1 tokens.
        """
        raise NotImplementedError("Attention.forward")


class Block(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.norm1 = nn.RMSNorm(cfg.d_model)
        self.attn = Attention(cfg)
        self.norm2 = nn.RMSNorm(cfg.d_model)
        self.mlp = nn.Sequential(nn.Linear(cfg.d_model, 4 * cfg.d_model), nn.SiLU(),
                                 nn.Linear(4 * cfg.d_model, cfg.d_model))

    def forward(self, x, cache=None):
        h, cache = self.attn(self.norm1(x), cache)
        x = x + h
        return x + self.mlp(self.norm2(x)), cache


class Model(nn.Module):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.embed = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.blocks = nn.ModuleList(Block(cfg) for _ in range(cfg.n_layers))
        self.norm = nn.RMSNorm(cfg.d_model)
        self.head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=False)

    def forward(self, ids, caches=None):
        """ids: (batch, T), the new tokens only. Returns (logits, list of one cache per layer)."""
        caches = caches or [None] * len(self.blocks)
        x = self.embed(ids)
        new_caches = []
        for block, cache in zip(self.blocks, caches):
            x, cache = block(x, cache)
            new_caches.append(cache)
        return self.head(self.norm(x)), new_caches


@torch.no_grad()
def generate(model, prompt, n_new):
    """Greedy decoding. prompt: (batch, T). Returns (batch, T + n_new).

    The prompt goes through the model once; after that, each step feeds only the last token.
    """
    raise NotImplementedError("generate")


def cache_bytes(cfg, n_tokens, batch=1, bytes_per_number=2):
    """Memory of the KV cache of the whole model after n_tokens tokens.

    With a window w, the cache holds at most w - 1 tokens (see LayerCache).
    """
    raise NotImplementedError("cache_bytes")


if __name__ == "__main__":
    torch.manual_seed(0)
    model = Model(Config())
    print(generate(model, torch.tensor([[1, 2, 3]]), 8))
    llama = Config(d_model=4096, n_layers=32, n_heads=32, n_kv_heads=8)
    print(f"Llama 3 8B, 8,192 tokens: {cache_bytes(llama, 8192) / 2**30:.2f} GiB")
