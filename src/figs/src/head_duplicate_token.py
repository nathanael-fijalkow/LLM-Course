"""Draw src/figs/head_duplicate_token.svg: a duplicate token head (see attention_heads_common.py).

At a token, the head attends to an earlier occurrence of the same token.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from attention_heads_common import draw

tokens = ["Harry", "Potter", "went", "to", "the", "park", ".", "Harry"]
fig, ax = draw(tokens, query=7, keys=[0], writes='"this token already appeared"')
style.save(fig, "head_duplicate_token")
