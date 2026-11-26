"""Draw src/figs/mlp_classic.svg: the classical MLP of a Transformer block as a circuit, from left to right.

The input x (dimension d) is expanded to 4d hidden features by W_1, an activation (ReLU or GELU) is applied to each
of them, and W_2 brings the result back to dimension d. The two matrices hold 2 * 4d^2 = 8d^2 parameters. Drawn
with the same conventions as swiglu_circuit.svg, so that the two can be compared.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(12, 2.6), facecolor="none")
ax.set_xlim(0, 12.4)
ax.set_ylim(0.3, 2.9)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, note=None, size=17):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=box, ec=edge, lw=2))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size)
    if note:
        style.tex(ax, xc, yc - h / 2 - 0.35, note, ha="center", va="center", fontsize=15, color=muted)


def arrow(p, q, label=None):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=muted, lw=2, shrinkA=0, shrinkB=0))
    if label:
        style.tex(ax, (p[0] + q[0]) / 2, p[1] + 0.25, label, ha="center", va="center", fontsize=15, color=muted)


Y = 1.7
style.tex(ax, 0.45, Y, r"$x$", ha="center", va="center", fontsize=24)
arrow((0.8, Y), (2.2, Y), label=r"$d$")
rbox(3.0, Y, 1.6, 0.75, blue, r"$W_1$", r"$d \times 4d$")
arrow((3.8, Y), (5.4, Y), label=r"$4d$")
rbox(6.2, Y, 1.6, 0.75, orange, r"$\mathrm{ReLU}$")
arrow((7.0, Y), (8.9, Y), label=r"$4d$")
rbox(9.7, Y, 1.6, 0.75, green, r"$W_2$", r"$4d \times d$")
arrow((10.5, Y), (11.6, Y), label=r"$d$")
style.tex(ax, 11.95, Y, r"$y$", ha="center", va="center", fontsize=24)
style.save(fig, "mlp_classic")
