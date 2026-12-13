"""Draw src/figs/superposition_relu.svg: how the ReLU removes interference in the toy model (Section 9.7).

Left: the antipodal pair of two features in one dimension (W_1 = 1, W_2 = -1, b = 0). The outputs
x'_1 = ReLU(h) and x'_2 = ReLU(-h) split the line: feature 1 owns h > 0, feature 2 owns h < 0, so a single
active feature is reconstructed exactly.
Right: when both features are active (x_1 = 0.8, x_2 = 0.5), h = x_1 - x_2 = 0.3 mixes them, and both
reconstructions are wrong: x'_1 = 0.3 instead of 0.8, x'_2 = 0 instead of 0.5.
"""
import numpy as np
import matplotlib.pyplot as plt

import style

FG, MUTED, BLUE, ORANGE, GREEN, RED = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900", "#dc322f"
plt.rcParams.update({"font.size": 17, "text.color": FG, "axes.labelcolor": FG, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.edgecolor": MUTED})

fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 3.5), facecolor="none")
for ax in (a1, a2):
    ax.set_facecolor("none")
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_position("zero"); ax.spines["bottom"].set_position("zero")
    ax.set_xticks([]); ax.set_yticks([])

# left: antipodal pair
h = np.linspace(-1.2, 1.2, 200)
a1.plot(h, np.maximum(h, 0), color=BLUE, lw=3.5)
a1.plot(h, np.maximum(-h, 0), color=ORANGE, lw=3.5)
a = 0.8
a1.plot([a], [a], "o", color=BLUE, ms=10, zorder=5); a1.plot([-a], [a], "o", color=ORANGE, ms=10, zorder=5)
a1.plot([a, a], [0, a], color=BLUE, lw=1.2, ls=":"); a1.plot([-a, -a], [0, a], color=ORANGE, lw=1.2, ls=":")
style.tex(a1, 0.08, 1.45, r"$x'_1 = \mathrm{ReLU}(h)$", color=BLUE, ha="left", va="center", fontsize=21)
style.tex(a1, -0.08, 1.45, r"$x'_2 = \mathrm{ReLU}(-h)$", color=ORANGE, ha="right", va="center", fontsize=21)
a1.text(a, -0.08, "only $x_1 = a$", color=BLUE, ha="center", va="top", fontsize=16)
a1.text(-a, -0.08, "only $x_2 = a$", color=ORANGE, ha="center", va="top", fontsize=16)
style.tex(a1, 1.3, 0.0, r"$h$", color=FG, ha="left", va="center", fontsize=22)
a1.set_xlim(-1.3, 1.4); a1.set_ylim(-0.32, 1.6)
a1.set_title("antipodal pair, $b = 0$", color=FG, fontsize=17, pad=6)

# right: both features active, x_1 = 0.8 and x_2 = 0.5, so h = 0.3
x1, x2 = 0.8, 0.5
hb = x1 - x2
a2.plot(h, np.maximum(h, 0), color=BLUE, lw=3.5, alpha=0.35)
a2.plot(h, np.maximum(-h, 0), color=ORANGE, lw=3.5, alpha=0.35)
a2.plot([hb, hb], [0, 1.0], color=FG, lw=1.2, ls=":")
a2.plot([hb], [hb], "o", color=BLUE, ms=10, zorder=5)
a2.plot([hb], [0], "o", color=ORANGE, ms=10, zorder=5)
a2.plot([hb], [x1], "o", mfc="none", mec=BLUE, mew=2, ms=10, zorder=5)
a2.plot([hb], [x2], "o", mfc="none", mec=ORANGE, mew=2, ms=10, zorder=5)
style.tex(a2, hb + 0.08, x1, r"wanted $x_1 = 0.8$", color=BLUE, ha="left", va="center", fontsize=17)
style.tex(a2, hb + 0.08, x2, r"wanted $x_2 = 0.5$", color=ORANGE, ha="left", va="center", fontsize=17)
style.tex(a2, hb + 0.08, hb - 0.02, r"$x'_1 = 0.3$", color=BLUE, ha="left", va="top", fontsize=17)
style.tex(a2, hb + 0.1, -0.06, r"$x'_2 = 0$", color=ORANGE, ha="left", va="top", fontsize=17)
style.tex(a2, hb - 0.06, 1.06, r"$h = x_1 - x_2 = 0.3$", color=FG, ha="left", va="bottom", fontsize=17)
style.tex(a2, 1.3, 0.0, r"$h$", color=FG, ha="left", va="center", fontsize=22)
a2.set_xlim(-1.3, 1.4); a2.set_ylim(-0.32, 1.6)
a2.set_title("both active: both outputs wrong", color=FG, fontsize=17, pad=6)

fig.tight_layout(w_pad=3)
style.save(fig, "superposition_relu")
