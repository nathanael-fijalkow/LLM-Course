"""Draw src/figs/head_induction.svg: an induction head (see attention_heads_common.py).

At the second Harry, the head attends to the token that followed the first Harry, found thanks to the
previous token head (Potter is marked "the token before me is Harry"), and copies it: it predicts Potter.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from attention_heads_common import draw

tokens = ["Harry", "Potter", "went", "to", "the", "park", ".", "Harry"]
fig, ax = draw(tokens, query=7, keys=[1], writes='copies "Potter"', output="Potter")
style.save(fig, "head_induction")
