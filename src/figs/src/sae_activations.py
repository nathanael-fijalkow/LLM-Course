"""Draw src/figs/sae_activations.svg: the activation functions of sparse autoencoders.

Left, the ReLU of the vanilla SAE (trained with an L1 penalty): the latent is active as soon as its
pre-activation z is positive, and equals z. Middle, JumpReLU with threshold theta (trained with an L0 penalty):
the latent is zero below theta, then jumps to theta and equals z. Right, TopK: not a function of one latent but a
selection across latents: the k largest pre-activations of the token are kept, the others are set to zero.
"""
import numpy as np
import matplotlib.pyplot as plt

import style

FG, MUTED, BLUE, ORANGE, BOX = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#073642"
plt.rcParams.update({"font.size": 18, "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG,
                     "ytick.color": FG, "axes.edgecolor": MUTED})

fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), facecolor="none")
z = np.linspace(-1.5, 3, 400)
theta = 1.0

for ax in axes[:2]:
    ax.axhline(0, color=MUTED, lw=1)
    ax.axvline(0, color=MUTED, lw=1)
    ax.plot(z, z, color=MUTED, lw=1, ls=":")
    ax.set_xlim(-1.5, 3); ax.set_ylim(-0.6, 3.2)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel(r"pre-activation $z$", fontsize=19)

ax = axes[0]
ax.plot(z, np.maximum(z, 0), color=BLUE, lw=3.5)
style.tex(ax, -1.4, 3.6, r"ReLU: $f = \max(0, z)$", fontsize=22, color=FG)
style.tex(ax, 0.3, 2.6, r"penalty $\lambda\, f$", fontsize=20, color=BLUE)

ax = axes[1]
ax.plot(z[z < theta], 0 * z[z < theta], color=ORANGE, lw=3.5)
ax.plot(z[z >= theta], z[z >= theta], color=ORANGE, lw=3.5)
ax.plot([theta, theta], [0, theta], color=ORANGE, lw=1.5, ls="--")
ax.scatter([theta], [0], s=60, facecolor="none", edgecolor=ORANGE, lw=2, zorder=3)
ax.scatter([theta], [theta], s=60, color=ORANGE, zorder=3)
ax.set_xticks([theta], [r"$\theta$"], fontsize=18)
style.tex(ax, -1.4, 3.6, r"JumpReLU: $f = z\, H(z - \theta)$", fontsize=22, color=FG)
style.tex(ax, -1.3, 2.6, r"penalty $\lambda\, \mathbf{1}[f > 0]$", fontsize=20, color=ORANGE)

ax = axes[2]
rng = np.random.default_rng(3)
pre = np.round(rng.normal(0.4, 1.0, 12), 2)
keep = np.argsort(pre)[-3:]
colours = [ORANGE if i in keep else MUTED for i in range(12)]
ax.bar(range(12), pre, color=colours, alpha=1.0, width=0.7)
for i in range(12):
    if i not in keep:
        ax.plot([i - 0.35, i + 0.35], [0, 0], color=FG, lw=2)
ax.axhline(0, color=MUTED, lw=1)
ax.set_xticks(range(12), [rf"${i + 1}$" for i in range(12)], fontsize=13)
ax.set_yticks([])
ax.set_xlabel(r"latent $i$", fontsize=19)
style.tex(ax, -0.5, pre.max() + 0.75, r"TopK: keep the $k = 3$ largest", fontsize=22, color=FG)
ax.text(7.9, pre.min() + 0.75, "kept", color=ORANGE, fontsize=19)
ax.text(7.9, pre.min() + 0.15, "set to 0", color=MUTED, fontsize=19)

for ax in axes:
    ax.set_facecolor("none")
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
fig.tight_layout(w_pad=2.5)
style.save(fig, "sae_activations")
