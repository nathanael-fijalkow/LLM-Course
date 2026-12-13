"""Draw src/figs/mlp_classic.svg: the classical MLP of a Transformer block, with the dimensions visible.

Vectors are drawn as columns of cells, one per feature (d = 4 here, so 4d = 16). The up matrix W_up maps the
input x (dimension d) to 4d hidden features, ReLU is applied to each of them separately (the dimension does not
change, and the negative features become 0), and the down matrix W_down brings the result back to dimension d.
The matrices are drawn as trapezoids whose two sides have the heights of their input and output. Same colours as
swiglu_circuit.svg: W_up in blue, the activation in orange, W_down in green.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"text.color": fg})

D, H, C = 4, 16, 0.24                       # d, 4d, cell size
rng = np.random.default_rng(0)
hidden = np.abs(rng.standard_normal(H)) * rng.permutation(np.repeat([1, -1], H // 2))  # half of them negative: ReLU sets them to 0

fig, ax = plt.subplots(figsize=(12, 4.6), facecolor="none")
ax.set_xlim(-0.3, 11.3)
ax.set_ylim(-2.75, 2.45)
ax.set_aspect("equal")
ax.axis("off")


def column(xc, n, colour, alphas=None, label=None, dim=None):
    """A vector of n features, as a column of cells centred on (xc, 0)."""
    top = n * C / 2
    for k in range(n):
        a = 0.85 if alphas is None else alphas[k]
        ax.add_patch(Rectangle((xc - C / 2, top - (k + 1) * C), C, C, fc=colour, alpha=a, ec="none"))
        ax.add_patch(Rectangle((xc - C / 2, top - (k + 1) * C), C, C, fc="none", ec=fg, lw=0.6))
    if label:
        style.tex(ax, xc, top + 0.3, label, ha="center", va="center", fontsize=22, color=fg)
    if dim:
        style.tex(ax, xc, -top - 0.3, dim, ha="center", va="center", fontsize=17, color=muted)


def matrix(x0, x1, n0, n1, edge, label, note):
    """A matrix from dimension n0 to dimension n1, as a trapezoid."""
    h0, h1 = n0 * C / 2, n1 * C / 2
    ax.add_patch(Polygon([(x0, -h0), (x0, h0), (x1, h1), (x1, -h1)], closed=True, fc=box, ec=edge, lw=2))
    style.tex(ax, (x0 + x1) / 2, 0, label, ha="center", va="center", fontsize=20, color=fg)
    style.tex(ax, (x0 + x1) / 2, -max(h0, h1) - 0.3, note, ha="center", va="center", fontsize=16, color=muted)


X_IN, X_H, X_R, X_OUT = 0.4, 3.9, 6.9, 10.4
column(X_IN, D, fg, alphas=[0.35] * D, label=r"$x$", dim=r"$d$")
matrix(X_IN + 0.35, X_H - 0.35, D, H, blue, r"$W_{\mathrm{up}}$", r"$d \to 4d$")
column(X_H, H, blue, alphas=0.25 + 0.6 * np.abs(hidden) / np.abs(hidden).max(), dim=r"$4d$")

# ReLU: one arrow per feature, the dimension does not change; negative features become 0 (empty cells)
for k in range(H):
    y = H * C / 2 - (k + 0.5) * C
    ax.add_patch(FancyArrowPatch((X_H + 0.3, y), (X_R - 0.3, y), arrowstyle="-|>", mutation_scale=8,
                                 color=orange, lw=1, alpha=0.8, shrinkA=0, shrinkB=0))
style.tex(ax, (X_H + X_R) / 2, H * C / 2 + 0.3, r"$\mathrm{ReLU}$", ha="center", va="center", fontsize=20,
          color=orange)
style.tex(ax, (X_H + X_R) / 2, -H * C / 2 - 0.3, "entry by entry", ha="center", va="center", fontsize=16,
          color=muted)
relu = np.maximum(hidden, 0)
column(X_R, H, orange, alphas=np.where(relu > 0, 0.25 + 0.6 * relu / relu.max(), 0.0), dim=r"$4d$")

matrix(X_R + 0.35, X_OUT - 0.35, H, D, green, r"$W_{\mathrm{down}}$", r"$4d \to d$")
column(X_OUT, D, fg, alphas=[0.35] * D, label=r"$y$", dim=r"$d$")
style.save(fig, "mlp_classic")
