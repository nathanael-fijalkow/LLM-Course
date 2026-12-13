"""Draw src/figs/head_previous_token.svg: a previous token head (see attention_heads_common.py).

At every position, the head attends to the token just before and copies its identity.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from attention_heads_common import draw

tokens = ["Harry", "Potter", "went", "to", "the", "park", ".", "Harry"]
fig, ax = draw(tokens, query=1, keys=[0], writes='"the token before me is Harry"',
               faint=[(k, k - 1) for k in range(2, len(tokens))])
style.save(fig, "head_previous_token")
