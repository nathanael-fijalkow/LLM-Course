"""Draw src/figs/sae_dictionaries.svg: where four kinds of dictionaries read and write in a transformer.

Each panel shows the residual stream (vertical, input at the bottom) through two layers, l and l+1, with the MLP of
each layer branching off it (attention is left out). Dictionaries are in orange.
- Residual SAE: reads the stream at one point and reconstructs the same point; the dense MLP stays in between.
- Transcoder: reads the input of an MLP and predicts its output: it replaces the MLP (greyed out).
- Crosscoder: one dictionary reads the stream at several layers and reconstructs each of them.
- Cross-layer transcoder (CLT): the latents of layer l read the input of MLP l and write to the outputs of MLP l and
  of every later MLP.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, BOX = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#073642"

fig, axes = plt.subplots(1, 4, figsize=(15, 5.6), facecolor="none")
SX = 1.3                                   # x of the residual stream
LAYERS = {0: (1.0, 2.0), 1: (3.0, 4.0)}    # layer: (y where the MLP reads, y where it writes)
MX = 2.85                                  # x of the MLP boxes


def box(ax, x, y, w, h, label, col, face=BOX, ls="-", fs=18, tc=None):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.03,rounding_size=0.12",
                                facecolor=face, edgecolor=col, lw=2, ls=ls))
    ax.text(x, y, label, ha="center", va="center", fontsize=fs, color=tc or col)


def arrow(ax, a, b, col, lw=1.8, rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=13, lw=lw, color=col, ls=ls,
                                 shrinkA=0, shrinkB=0, connectionstyle=f"arc3,rad={rad}"))


LAB = {0: r"$^{(\ell)}$", 1: r"$^{(\ell+1)}$"}


def stream(ax, mlp_replaced=False):
    """The residual stream and, unless they are replaced by a dictionary, the two MLPs."""
    arrow(ax, (SX, -0.1), (SX, 5.0), BLUE, lw=3)
    for l, (yr, yw) in LAYERS.items():
        if not mlp_replaced:
            box(ax, MX, (yr + yw) / 2, 1.75, 0.6, "MLP" + LAB[l], MUTED, tc=MUTED, fs=16)
            ax.plot([SX, MX], [yr, yr], color=MUTED, lw=1.3)
            ax.plot([MX, MX], [yr, (yr + yw) / 2 - 0.28], color=MUTED, lw=1.3)
            arrow(ax, (MX, (yr + yw) / 2 + 0.28), (MX, yw), MUTED, lw=1.3)
            arrow(ax, (MX, yw), (SX + 0.05, yw), MUTED, lw=1.3)
        ax.scatter([SX, SX], [yr, yw], s=22, color=FG, zorder=5)


def replacement(ax, l, label):
    """A dictionary in place of the MLP of layer l: reads its input (solid), writes its output (dashed)."""
    yr, yw = LAYERS[l]
    ym = (yr + yw) / 2
    box(ax, MX, ym, 1.75, 0.6, label + LAB[l], ORANGE, fs=16)
    arrow(ax, (SX, yr), (MX - 0.88, ym - 0.12), ORANGE, rad=0.25)
    arrow(ax, (MX - 0.88, ym + 0.12), (SX + 0.03, yw), ORANGE, rad=0.25, ls=(0, (3, 2)))


for ax in axes:
    ax.set_xlim(-0.9, 4.0); ax.set_ylim(-0.6, 6.0); ax.axis("off")

# residual SAEs: read and reconstruct the stream at one point, here before each MLP
ax = axes[0]
stream(ax)
for l, (yr, yw) in LAYERS.items():
    box(ax, -0.15, yr + 0.45, 1.05, 0.5, "SAE", ORANGE, fs=18)
    arrow(ax, (SX, yr), (0.38, yr + 0.3), ORANGE, rad=-0.2)
    arrow(ax, (0.38, yr + 0.6), (SX, yr + 0.02), ORANGE, rad=-0.6, ls=(0, (3, 2)))
ax.text(-0.85, 5.55, "residual SAE", fontsize=24, color=FG)
ax.text(-0.85, -0.55, "reads $x$, rebuilds $x$:\nthe MLP stays in between", fontsize=18, color=MUTED, va="top")

# transcoders: replace each MLP, from its input to its output
ax = axes[1]
stream(ax, mlp_replaced=True)
for l in LAYERS:
    replacement(ax, l, "TC")
ax.text(-0.85, 5.55, "transcoder", fontsize=24, color=FG)
ax.text(-0.85, -0.55, "reads the MLP's input,\npredicts its output", fontsize=18, color=MUTED, va="top")

# crosscoder: one dictionary, read from and written to several layers
ax = axes[2]
stream(ax)
box(ax, -0.22, 2.5, 1.0, 3.4, "", ORANGE)
ax.text(-0.22, 2.5, "cross-\ncoder", ha="center", va="center", fontsize=16, color=ORANGE)
for y in [1.0, 3.0]:
    arrow(ax, (SX, y), (0.3, y - 0.05), ORANGE)
    arrow(ax, (0.3, y + 0.35), (SX - 0.02, y + 0.05), ORANGE, ls=(0, (3, 2)))
ax.text(-0.85, 5.55, "crosscoder", fontsize=24, color=FG)
ax.text(-0.85, -0.55, "one latent for all layers:\nreads and rebuilds each", fontsize=18, color=MUTED, va="top")

# cross-layer transcoder: latents of layer l write to the MLP outputs of l and l+1
ax = axes[3]
stream(ax, mlp_replaced=True)
replacement(ax, 0, "CLT")
replacement(ax, 1, "CLT")
ax.plot([MX + 0.88, 3.9, 3.9], [1.5, 1.5, 4.3], color=ORANGE, lw=1.8, ls=(0, (3, 2)))
arrow(ax, (3.9, 4.3), (SX + 0.03, 4.05), ORANGE, ls=(0, (3, 2)))
ax.text(-0.85, 5.55, "cross-layer transcoder", fontsize=24, color=FG)
ax.text(-0.85, -0.55, "layer $\\ell$ writes to the MLP\noutputs of all later layers", fontsize=18, color=MUTED,
        va="top")

fig.tight_layout(w_pad=0.5)
style.save(fig, "sae_dictionaries")
