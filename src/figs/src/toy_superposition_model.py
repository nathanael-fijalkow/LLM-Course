"""Draw src/figs/toy_superposition_model.svg: the toy model of superposition (Elhage et al., 2022).

n = 5 features x are compressed into m = 2 hidden dimensions h = x W, then decoded with the same matrix,
x' = ReLU(h W^T + b). Each column of boxes is a vector, one box per coordinate.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fg, blue, orange, node, muted = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#93a1a1"

fig, ax = plt.subplots(figsize=(10.4, 5.8), facecolor="none")
ax.set_facecolor("none"); ax.axis("off")

S = 0.7                                             # box size, in data units
COLS = {"x": 0.0, "h": 5.0, "o": 10.0}

def column(x, n, color):
    ys = [(n - 1) * S / 2 - k * S for k in range(n)]
    for y in ys:
        ax.add_patch(FancyBboxPatch((x - S / 2 + 0.05, y - S / 2 + 0.05), S - 0.1, S - 0.1,
                                    boxstyle="round,pad=0.02", fc=node, ec=color, lw=2))
    return ys

xs, hs, os_ = column(COLS["x"], 5, blue), column(COLS["h"], 2, orange), column(COLS["o"], 5, blue)
for a, b, ya, yb in [(COLS["x"], COLS["h"], xs, hs), (COLS["h"], COLS["o"], hs, os_)]:
    for y0 in ya:
        for y1 in yb:
            ax.plot([a + S / 2, b - S / 2], [y0, y1], color=muted, lw=0.6, alpha=0.5, zorder=0)

top = 2 * S + 0.75
for key, label in [("x", r"$x \in \mathbb{R}^n$"), ("h", r"$h \in \mathbb{R}^m$"), ("o", r"$x' \in \mathbb{R}^n$")]:
    style.tex(ax, COLS[key], top, label, ha="center", va="bottom", fontsize=20, color=fg)
for key, label in [("x", "features"), ("h", "hidden"), ("o", "reconstruction")]:
    ax.text(COLS[key], -2 * S - 0.6, label, ha="center", va="top", fontsize=15, color=muted)

style.tex(ax, 2.5, -2.55, r"$h = x\,W$", ha="center", va="top", fontsize=19, color=fg)
style.tex(ax, 7.5, -2.55, r"$x' = \mathrm{ReLU}(h\,W^\top + b)$", ha="center", va="top", fontsize=19, color=fg)
style.tex(ax, 2.5, -3.35, r"$W \in \mathbb{R}^{n \times m}$", ha="center", va="top", fontsize=15, color=muted)
ax.text(7.5, -3.35, r"the same $W$, transposed", ha="center", va="top", fontsize=15, color=muted)
ax.text(5.0, -4.15, r"here $n = 5$ features, $m = 2$ dimensions", ha="center", va="top", fontsize=15, color=muted)

ax.set_xlim(-1.5, 11.5); ax.set_ylim(-4.8, 2.9); ax.set_aspect("equal")
style.save(fig, "toy_superposition_model")
