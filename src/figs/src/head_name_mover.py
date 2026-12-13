"""Draw src/figs/head_name_mover.svg: a name mover head of the indirect object circuit
(see attention_heads_common.py).

At the last position, the head attends to the name that is not inhibited and copies it to the output.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from attention_heads_common import draw

tokens = ["When", "Mary", "and", "John", "went", "...", "John", "gave", "a", "drink", "to"]
fig, ax = draw(tokens, query=10, keys=[1], writes='copies "Mary"', output="Mary")
style.save(fig, "head_name_mover")
