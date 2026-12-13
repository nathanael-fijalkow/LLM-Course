"""Draw src/figs/sae_absorption.svg: why a sparsity penalty prefers feature absorption.

A child feature C (the token "short") always comes with its parent P ("starts with S"); their directions u_P and
u_C are orthogonal unit vectors, and the activation on "short" is x = u_P + u_C. Left, the faithful dictionary
(u_P, u_C) reconstructs x with two active latents (L0 = 2, L1 = 2). Right, the absorbing dictionary
(u_P, (u_P + u_C)/sqrt 2) reconstructs it with the child latent alone, of activation sqrt 2 (L0 = 1, L1 = sqrt 2),
while the parent latent stays silent. Other words starting with S (x = u_P) are reconstructed by the parent latent
in both cases.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, GREEN = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900"

fig, axes = plt.subplots(1, 2, figsize=(12, 4.4), facecolor="none")


def arrow(ax, a, b, col, lw=3, ls="-", ms=20):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=col, ls=ls,
                                 shrinkA=0, shrinkB=0))


for ax in axes:
    ax.set_xlim(-0.45, 1.95); ax.set_ylim(-0.3, 1.45); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([0, 1.6], [0, 0], color=MUTED, lw=1, ls=":"); ax.plot([0, 0], [0, 1.35], color=MUTED, lw=1, ls=":")
    ax.scatter([1], [1], s=110, color=FG, zorder=5)
    style.tex(ax, 1.05, 1.0, r"\textit{short}: $x = u_P + u_C$", fontsize=27, color=FG, va="bottom")


# faithful: two latents, coefficients 1 and 1
ax = axes[0]
arrow(ax, (0, 0), (1, 0), BLUE)
arrow(ax, (1, 0), (1, 1), GREEN)
style.tex(ax, 0.5, -0.07, r"$1 \cdot u_P$", fontsize=27, color=BLUE, ha="center", va="top")
style.tex(ax, 1.05, 0.45, r"$1 \cdot u_C$", fontsize=27, color=GREEN, va="center")
style.tex(ax, -0.3, 1.38, r"faithful: $L_0 = 2$, $L_1 = 2$", fontsize=29, color=FG, va="bottom")

# absorbed: the child latent alone, along (u_P + u_C)/sqrt 2, coefficient sqrt 2; the parent latent is silent
ax = axes[1]
arrow(ax, (0, 0), (1, 0), MUTED, lw=2, ls="--", ms=16)
arrow(ax, (0, 0), (1, 1), ORANGE)
style.tex(ax, 0.5, -0.07, r"$u_P$: silent", fontsize=27, color=MUTED, ha="center", va="top")
style.tex(ax, -0.02, 0.62, r"$\sqrt{2} \cdot \dfrac{u_P + u_C}{\sqrt 2}$", fontsize=27, color=ORANGE, ha="center",
          va="center")
style.tex(ax, -0.3, 1.38, r"absorbed: $L_0 = 1$, $L_1 = \sqrt 2$", fontsize=29, color=FG, va="bottom")

fig.tight_layout(w_pad=2)
style.save(fig, "sae_absorption")
