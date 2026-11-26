"""Draw src/figs/mamba_block.svg: the Mamba block (Gu and Dao, 2023) as a circuit, from left to right.

The input x (dimension d) goes into two branches, each expanded to 2d by a linear map. The upper branch mixes the
tokens: a short causal convolution over the last 4 tokens, SiLU, then the selective SSM. The lower branch is a gate,
SiLU of its linear map. The two are multiplied entry by entry and projected back to dimension d. Drawn with the same
conventions as swiglu_circuit.svg.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 18, "text.color": fg})

fig, ax = plt.subplots(figsize=(13, 4.4), facecolor="none")
ax.set_xlim(0, 13.0)
ax.set_ylim(0.15, 4.35)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, note=None, note_above=True, size=20):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=box, ec=edge, lw=2))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size)
    if note:
        ax.text(xc, yc + (h / 2 + 0.3) * (1 if note_above else -1), note, ha="center", va="center",
                fontsize=17, color=edge)


def arrow(p, q, label=None, above=True):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=muted, lw=2, shrinkA=0, shrinkB=0))
    if label:
        style.tex(ax, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + (0.25 if above else -0.25), label,
                  ha="center", va="center", fontsize=17, color=muted)


Y_UP, Y_LOW, Y_MID, W, H = 3.15, 1.15, 2.15, 1.3, 0.72
SPLIT, LIN, CONV, SILU, SSM, PX, OUT = 1.0, 2.1, 3.9, 5.7, 7.6, 9.3, 10.8

# input and split
style.tex(ax, 0.4, Y_MID, r"$x$", ha="center", va="center", fontsize=28)
ax.plot([0.65, SPLIT], [Y_MID, Y_MID], color=muted, lw=2)
ax.plot([SPLIT, SPLIT], [Y_LOW, Y_UP], color=muted, lw=2)
ax.scatter([SPLIT], [Y_MID], s=30, color=muted, zorder=3)
# upper branch: mixing tokens
arrow((SPLIT, Y_UP), (LIN - W / 2, Y_UP))
rbox(LIN, Y_UP, W, H, blue, r"$\mathrm{Linear}$", size=18)
arrow((LIN + W / 2, Y_UP), (CONV - W / 2, Y_UP), label=r"$2d$")
rbox(CONV, Y_UP, W, H, green, r"$\mathrm{Conv1d}$", "last 4 tokens", size=18)
arrow((CONV + W / 2, Y_UP), (SILU - W / 2, Y_UP))
rbox(SILU, Y_UP, W, H, muted, r"$\mathrm{SiLU}$", size=18)
arrow((SILU + W / 2, Y_UP), (SSM - W / 2, Y_UP))
rbox(SSM, Y_UP, W, H, orange, r"$\mathrm{SSM}$", "selective", size=18)
# lower branch: gate
arrow((SPLIT, Y_LOW), (LIN - W / 2, Y_LOW))
rbox(LIN, Y_LOW, W, H, blue, r"$\mathrm{Linear}$", size=18)
arrow((LIN + W / 2, Y_LOW), (SILU - W / 2, Y_LOW), label=r"$2d$")
rbox(SILU, Y_LOW, W, H, muted, r"$\mathrm{SiLU}$", "gate", note_above=False, size=18)
# product, projection, output
ax.add_patch(Circle((PX, Y_MID), 0.32, fc=box, ec=fg, lw=2))
style.tex(ax, PX, Y_MID, r"$\odot$", ha="center", va="center", fontsize=24)
arrow((SSM + W / 2, Y_UP), (PX - 0.24, Y_MID + 0.22))
arrow((SILU + W / 2, Y_LOW), (PX - 0.24, Y_MID - 0.22))
arrow((PX + 0.32, Y_MID), (OUT - W / 2, Y_MID))
rbox(OUT, Y_MID, W, H, blue, r"$\mathrm{Linear}$", size=18)
arrow((OUT + W / 2, Y_MID), (12.3, Y_MID), label=r"$d$")
style.tex(ax, 12.65, Y_MID, r"$y$", ha="center", va="center", fontsize=28)
style.save(fig, "mamba_block")
