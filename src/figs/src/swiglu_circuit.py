"""Draw src/figs/swiglu_circuit.svg: the SwiGLU MLP as a circuit, from left to right.

The input x (dimension d) goes into two branches: the gate branch x W_gate followed by Swish, which decides how
much of each of the h hidden features passes, and the up branch x W_up, which computes what passes. The two
vectors of dimension h are multiplied entry by entry, and W_down brings the result back to dimension d.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(12, 3.9), facecolor="none")
ax.set_xlim(0, 12.4)
ax.set_ylim(0.2, 4.4)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, face=box, size=17):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=face, ec=edge, lw=2))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size)


def arrow(p, q, color=muted, label=None, above=True):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=color, lw=2, shrinkA=0, shrinkB=0))
    if label:
        style.tex(ax, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + (0.22 if above else -0.22), label,
                  ha="center", va="center", fontsize=14, color=muted)


Y_GATE, Y_UP, Y_MID = 3.4, 1.2, 2.3
# input and split
style.tex(ax, 0.45, Y_MID, r"$x$", ha="center", va="center", fontsize=24)
ax.plot([0.75, 1.3], [Y_MID, Y_MID], color=muted, lw=2)
ax.plot([1.3, 1.3], [Y_UP, Y_GATE], color=muted, lw=2)
ax.scatter([1.3], [Y_MID], s=30, color=muted, zorder=3)
style.tex(ax, 0.95, Y_MID - 0.3, r"$d$", ha="center", va="center", fontsize=14, color=muted)
# gate branch
arrow((1.3, Y_GATE), (2.2, Y_GATE))
rbox(3.0, Y_GATE, 1.6, 0.75, orange, r"$W_{\mathrm{gate}}$")
arrow((3.8, Y_GATE), (5.0, Y_GATE), label=r"$h$")
rbox(5.8, Y_GATE, 1.6, 0.75, orange, r"$\mathrm{Swish}$")
ax.text(4.4, Y_GATE + 0.75, "how much passes", ha="center", va="center", fontsize=15, color=orange)
# up branch
arrow((1.3, Y_UP), (2.2, Y_UP))
rbox(3.0, Y_UP, 1.6, 0.75, blue, r"$W_{\mathrm{up}}$")
ax.text(4.4, Y_UP - 0.75, "what passes", ha="center", va="center", fontsize=15, color=blue)
# product
PX = 7.6
ax.add_patch(Circle((PX, Y_MID), 0.32, fc=box, ec=fg, lw=2))
style.tex(ax, PX, Y_MID, r"$\odot$", ha="center", va="center", fontsize=22)
arrow((6.6, Y_GATE), (PX - 0.24, Y_MID + 0.22))
arrow((3.8, Y_UP), (PX - 0.24, Y_MID - 0.22), label=r"$h$", above=False)
# down projection and output
arrow((PX + 0.32, Y_MID), (8.9, Y_MID), label=r"$h$")
rbox(9.7, Y_MID, 1.6, 0.75, green, r"$W_{\mathrm{down}}$")
arrow((10.5, Y_MID), (11.6, Y_MID), label=r"$d$")
style.tex(ax, 11.95, Y_MID, r"$y$", ha="center", va="center", fontsize=24)
style.save(fig, "swiglu_circuit")
