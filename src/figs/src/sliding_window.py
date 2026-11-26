"""Draw src/figs/sliding_window.svg: next-token prediction at every position of a sentence.

Each row is one training example taken from the same sentence: the context (the tokens up to position t, in blue)
and the token to predict (position t + 1, in orange). One forward pass over the sentence computes all the rows at
once: a sequence of T tokens gives T next-token predictions.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import style

fg, muted, box, blue, orange = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16"
plt.rcParams.update({"font.size": 16, "text.color": fg})

tokens = ["The", "cat", "sat", "on", "the", "mat"]
W, H, GAP = 1.25, 0.6, 0.12
n = len(tokens) - 1
fig, ax = plt.subplots(figsize=(11, 4.3), facecolor="none")
ax.set_xlim(-2.2, len(tokens) * (W + GAP) + 0.2)
ax.set_ylim(-0.4, n * (H + GAP) + 0.6)
ax.axis("off")


def token(i, row, text, face, edge, color=fg):
    x = i * (W + GAP)
    y = (n - 1 - row) * (H + GAP)
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0,rounding_size=0.08", fc=face, ec=edge, lw=1.8))
    ax.text(x + W / 2, y + H / 2, text, ha="center", va="center", fontsize=16, color=color)
    return x, y


for row in range(n):                               # predict token row + 1 from tokens 0..row
    for i in range(row + 1):
        token(i, row, tokens[i], box, blue)
    x, y = token(row + 1, row, tokens[row + 1], "none", orange, orange)
    ax.annotate("", xy=(x - 0.02, y + H / 2), xytext=(x - GAP - 0.02, y + H / 2),
                arrowprops=dict(arrowstyle="-|>", color=orange, lw=1.5))
    ax.text(-0.25, y + H / 2, f"position {row + 1}", ha="right", va="center", fontsize=14, color=muted)
top = n * (H + GAP) + 0.25
ax.text(0.5 * (W + GAP) * 2 - 0.6, top, "context", ha="center", va="center", fontsize=15, color=blue)
ax.text(4.6 * (W + GAP), top, "next token to predict", ha="center", va="center", fontsize=15, color=orange)
style.save(fig, "sliding_window")
