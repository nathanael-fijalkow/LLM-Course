# 1. Attention with a KV cache

**Lectures:** Part 2, advanced architectures (Section 2.5 for RoPE), and Session 5, [David's slides on inference](../../david/lecture05_inference.pdf), for the KV cache, grouped-query attention and sliding windows. It builds on the decoder of Part 1.

To generate text, a decoder does not recompute the keys and values of the past tokens at each step: it keeps them in the KV cache. You write the attention layer of a small modern decoder, with:

- **grouped-query attention** (GQA): several query heads share one key and value head, so the cache is smaller;
- **RoPE**, given to you: the new tokens must be rotated by their true positions;
- an optional **sliding window**: a token sees only the last `window` tokens, itself included, so the cache can forget the older ones. The next token sees itself and the `w - 1` tokens before it, so the cache keeps at most `w - 1` tokens.

In `exercise.py`, write `Attention.forward`, `generate` and `cache_bytes`.

```sh
python grader.py
```

**Questions.** With a window, what is the size of the cache after a very long text? Stacked layers with a window of `w` tokens: how far back can the last layer see?
