"""Draw src/figs/trm_recursion.svg: one supervision step of the Tiny Recursive Model (TRM), unrolled in time.

TRM keeps three tensors: the embedded question x, the current answer y and a latent "scratchpad" z. A cycle
updates z n times, z <- f(x + y + z), then the answer once, y <- f(y + z), with the same small network f. One
supervision step runs T cycles: the first T - 1 without gradient (faded), the last one with backpropagation through
all its n + 1 calls. Here n = 6 and T = 3, as in the paper: 21 calls of a 2-layer network, an effective depth of 42.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import style

fg, muted, box, blue, orange, green, red = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900", "#dc322f"
plt.rcParams.update({"font.size": 15, "text.color": fg})

n, T = 6, 3
W, H, GAP, CGAP = 0.42, 0.62, 0.09, 0.55
fig, ax = plt.subplots(figsize=(13, 3.9), facecolor="none")
x0 = 0.6
width = T * ((n + 1) * (W + GAP) + CGAP)
ax.set_xlim(-0.3, x0 + width + 0.5)
ax.set_ylim(-1.35, 2.25)
ax.axis("off")
Y = 0.3
x = x0
for c in range(T):
    grad = c == T - 1
    a = 1.0 if grad else 0.38
    start = x
    for k in range(n + 1):
        colour = blue if k < n else orange
        ax.add_patch(FancyBboxPatch((x, Y), W, H, boxstyle="round,pad=0,rounding_size=0.06", fc=box, ec=colour,
                                    lw=2, alpha=a))
        style.tex(ax, x + W / 2, Y + H / 2, r"$z$" if k < n else r"$y$", ha="center", va="center", fontsize=16,
                  color=colour, alpha=a)
        if k < n:                                  # x enters every latent update
            ax.add_patch(FancyArrowPatch((x + W / 2, Y - 0.42), (x + W / 2, Y), arrowstyle="-|>", mutation_scale=10,
                                         color=green, lw=1.2, alpha=a, shrinkA=0, shrinkB=0))
        if k < n or c < T - 1:
            ax.add_patch(FancyArrowPatch((x + W, Y + H / 2), (x + W + (GAP if k < n else CGAP), Y + H / 2),
                                         arrowstyle="-|>", mutation_scale=10, color=muted, lw=1.2, alpha=a,
                                         shrinkA=0, shrinkB=0))
        x += W + GAP
    end = x - GAP
    label = "with gradient" if grad else "no gradient"
    ax.text((start + end) / 2, Y + H + 0.35, f"cycle {c + 1}: {label}", ha="center", va="center", fontsize=14,
            color=fg if grad else muted)
    if grad:                                       # backpropagation through the whole last cycle
        ax.add_patch(FancyArrowPatch((end, Y + H + 0.75), (start, Y + H + 0.75), arrowstyle="-|>", mutation_scale=14,
                                     color=red, lw=2, shrinkA=0, shrinkB=0))
        ax.text((start + end) / 2, Y + H + 1.05, "backpropagation", ha="center", va="center", fontsize=13, color=red)
    x += CGAP - GAP
style.tex(ax, x0 - 0.15, Y - 0.62, r"$x$", ha="right", va="center", fontsize=18, color=green)
ax.plot([x0, x0 + width - CGAP], [Y - 0.42, Y - 0.42], color=green, lw=1.2, alpha=0.6)
style.tex(ax, x0, -1.05, r"$n$ times: $z \leftarrow f(x + y + z)$ (latent reasoning), then once: $y \leftarrow f(y + z)$ "
          r"(new answer); $T$ cycles", ha="left", va="center", fontsize=15, color=fg)
style.save(fig, "trm_recursion")
