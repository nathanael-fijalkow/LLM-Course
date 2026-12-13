"""Draw src/figs/superposition_neurons.svg: why superposition makes neurons polysemantic (Section 9.7).

Five feature directions stored in a layer of two neurons. The neurons are the coordinate axes; the features are
not aligned with them. A neuron responds to every feature whose direction has a positive coordinate on its
axis: here neuron 1 responds to three unrelated features (dashed projections).
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, GREEN = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900"

features = {"citations": 15, "Korean": 62, "DNA": 135, "base64": 205, "HTTP": 288}   # angle in degrees
fires = {"citations", "Korean", "HTTP"}                                               # positive on neuron 1

fig, ax = plt.subplots(figsize=(11.5, 4.2), facecolor="none")
ax.set_facecolor("none"); ax.axis("off"); ax.set_aspect("equal")

for a, b in [((-1.35, 0), (1.45, 0)), ((0, -1.3), (0, 1.4))]:
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, lw=1.6, color=MUTED, zorder=1))
ax.text(1.5, -0.04, "neuron 1", color=ORANGE, fontsize=20, ha="left", va="center")
ax.text(0.05, 1.45, "neuron 2", color=MUTED, fontsize=20, ha="left", va="bottom")

for name, deg in features.items():
    t = np.deg2rad(deg)
    u = np.array([np.cos(t), np.sin(t)])
    on = name in fires
    ax.add_patch(FancyArrowPatch((0, 0), u, arrowstyle="-|>", mutation_scale=22, lw=3, zorder=3, shrinkA=0,
                                 shrinkB=0, color=BLUE))
    r = 1.13
    ha = "left" if u[0] > 0.2 else "right" if u[0] < -0.2 else "center"
    ax.text(r * u[0], r * u[1], name, color=FG, fontsize=19, ha=ha, va="center")
    if on:                                       # projection on the axis of neuron 1
        ax.plot([u[0], u[0]], [u[1], 0], color=ORANGE, lw=1.8, ls=(0, (4, 3)), zorder=2)
        ax.plot(u[0], 0, "o", color=ORANGE, ms=9, zorder=4)

ax.text(2.75, 0.75, "5 features, 2 neurons:\nno basis contains\nall the directions", color=BLUE, fontsize=20,
        ha="left", va="center", linespacing=1.35)
ax.text(2.75, -0.75, "neuron 1 fires for\ncitations, Korean and\nHTTP: polysemantic", color=ORANGE, fontsize=20,
        ha="left", va="center", linespacing=1.35)
ax.set_xlim(-1.7, 5.4); ax.set_ylim(-1.3, 1.72)
style.save(fig, "superposition_neurons")
