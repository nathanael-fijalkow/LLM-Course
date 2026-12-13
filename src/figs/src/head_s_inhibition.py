"""Draw src/figs/head_s_inhibition.svg: an S-inhibition head of the indirect object circuit
(see attention_heads_common.py).

At the last position, the head attends to the repeated name and writes a signal that later heads read in
their queries: do not attend to John.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from attention_heads_common import draw

tokens = ["When", "Mary", "and", "John", "went", "...", "John", "gave", "a", "drink", "to"]
fig, ax = draw(tokens, query=10, keys=[6], writes='"John is repeated: ignore it"')
style.save(fig, "head_s_inhibition")
