"""Draw src/figs/sae_shrinkage.svg: the optimal activation of one latent under an L1 and an L0 penalty.

For one latent with unit direction u and projection z = x . u, the best activation minimizes (z - f)^2 + penalty.
With the L1 penalty lambda f, it is the soft threshold max(0, z - lambda/2): every active latent is shifted down by
lambda/2 (shrinkage). With the L0 penalty lambda 1[f > 0], it is the hard threshold z H(z - sqrt(lambda)): zero below
the threshold, exactly z above, which is a JumpReLU with theta = sqrt(lambda).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16"
plt.rcParams.update({"font.size": 18, "text.color": FG, "axes.labelcolor": FG, "axes.edgecolor": MUTED})

lam = 1.0
z = np.linspace(-0.5, 3.0, 800)
fig, axes = plt.subplots(1, 2, figsize=(12, 3.9), facecolor="none", sharey=True)

for ax in axes:
    ax.set_facecolor("none")
    ax.axhline(0, color=MUTED, lw=1); ax.axvline(0, color=MUTED, lw=1)
    ax.plot(z, z, color=MUTED, lw=1.5, ls=":")
    ax.set_xlim(-0.5, 3.0); ax.set_ylim(-0.3, 3.0)
    ax.set_yticks([])
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    style.tex(ax, 2.95, -0.25, r"$z = x \cdot u$", fontsize=20, color=FG, ha="right", va="top")
    ax.text(2.2, 2.75, "$f = z$", color=MUTED, fontsize=18, ha="right")

ax = axes[0]
ax.plot(z, np.maximum(0, z - lam / 2), color=BLUE, lw=3.5)
for z0 in [1.4, 2.4]:
    ax.add_patch(FancyArrowPatch((z0, z0 - 0.04), (z0, z0 - lam / 2 + 0.04), arrowstyle="<|-|>", mutation_scale=13,
                                 lw=1.6, color=FG))
style.tex(ax, 1.65, 0.55, r"shrinkage $\lambda/2$", fontsize=19, color=BLUE, va="center")
ax.set_xticks([lam / 2], [r"$\lambda/2$"], fontsize=18)
style.tex(ax, -0.45, 3.35, r"$L_1$ penalty $\lambda f$: $f^* = \max(0, z - \lambda/2)$", fontsize=21, color=BLUE)

ax = axes[1]
th = np.sqrt(lam)
ax.plot(z[z < th], 0 * z[z < th], color=ORANGE, lw=3.5)
ax.plot(z[z >= th], z[z >= th], color=ORANGE, lw=3.5)
ax.plot([th, th], [0, th], color=ORANGE, lw=1.5, ls="--")
ax.set_xticks([th], [r"$\sqrt{\lambda}$"], fontsize=18)
style.tex(ax, -0.45, 3.35, r"$L_0$ penalty $\lambda\,\mathbf{1}[f > 0]$: $f^* = z\, H(z - \sqrt{\lambda})$", fontsize=21,
          color=ORANGE)
ax.text(1.75, 0.9, "no shrinkage", color=ORANGE, fontsize=18)

fig.tight_layout(w_pad=3)
style.save(fig, "sae_shrinkage")
