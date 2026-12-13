"""Draw src/figs/belief_mess3_hmm.svg: the Mess3 hidden Markov model as a graph.

Three hidden states on a triangle. At each step the state stays with probability 1 - 2x and jumps to each
other state with probability x; then the new state emits its own token (A for s_1, B for s_2, C for s_3)
with probability alpha, and each of the two other tokens with probability (1 - alpha) / 2.
"""
import numpy as np
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import Circle, FancyArrowPatch
from mess3_common import FG, BOX, MUTED, STATE_COLORS

fig, ax = plt.subplots(figsize=(10, 6.2), facecolor="none")
ax.set_facecolor("none")
R = 0.16
pos = np.array([[0.0, 0.0], [2.0, 0.0], [1.0, np.sqrt(3)]])
center = pos.mean(0)
tokens = "ABC"

for i, (p, col) in enumerate(zip(pos, STATE_COLORS)):
    ax.add_patch(Circle(p, R, facecolor=BOX, edgecolor=col, lw=3, zorder=3))
    style.tex(ax, *p, rf"$s_{i + 1}$", color=FG, fontsize=22, ha="center", va="center", zorder=4)
    out = (p - center) / np.linalg.norm(p - center)
    # self-loop, pointing away from the centre: the part of a small circle that lies outside the state
    c, r = p + out * (R + 0.09), 0.14
    th = np.linspace(0, 2 * np.pi, 200)
    ring = c + r * np.c_[np.cos(th), np.sin(th)]
    ring = np.roll(ring, -np.argmin(((ring - p) ** 2).sum(1)), axis=0)   # start at the point nearest the state
    ring = ring[np.linalg.norm(ring - p, axis=1) > R + 0.01]
    ax.add_patch(FancyArrowPatch(path=Path(ring), arrowstyle="-|>", mutation_scale=16, color=MUTED, lw=1.6, zorder=2))
    lp = p + 0.72 * out
    style.tex(ax, *lp, r"$1-2x$", color=MUTED, fontsize=17, ha="center", va="center")
    # emission
    ep = p + out * 1.12 + np.array([0, 0.0])
    style.tex(ax, *ep, rf"emits $\mathtt{{{tokens[i]}}}$ w.p. $\alpha$", color=col, fontsize=17,
              ha="center", va="center")

for i in range(3):
    for j in range(3):
        if i == j:
            continue
        d = (pos[j] - pos[i]) / np.linalg.norm(pos[j] - pos[i])
        ax.add_patch(FancyArrowPatch(pos[i] + R * d, pos[j] - R * d, connectionstyle="arc3,rad=0.18",
                                     arrowstyle="-|>", mutation_scale=16, color=MUTED, lw=1.4, zorder=2))
    j = (i + 1) % 3
    mid = (pos[i] + pos[j]) / 2
    style.tex(ax, *(mid + 0.3 * (mid - center) / np.linalg.norm(mid - center)), r"$x$", color=MUTED, fontsize=18,
              ha="center", va="center")

style.tex(ax, 1.0, -1.05, r"other tokens w.p. $\frac{1-\alpha}{2}$ each; \quad here $x = 0.05$, $\alpha = 0.85$",
          color=FG, fontsize=17, ha="center", va="center")
ax.set_xlim(-1.1, 3.1); ax.set_ylim(-1.25, 2.95); ax.set_aspect("equal"); ax.axis("off")
style.save(fig, "belief_mess3_hmm")
