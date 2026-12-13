"""Draw src/figs/belief_mess3.svg: the beliefs of the Mess3 process in the 2-simplex.

Left: the beliefs reachable after 1, 2, 3 and 4 tokens, starting from the stationary belief (the centre);
each token applies one of three Bayesian maps, so the beliefs form a tree. Right: the beliefs along one
long sampled sequence, which fill a fractal, the attractor of the three maps (an iterated function system).
Each point is coloured by mixing the colours of the three states according to the belief.
"""
import numpy as np
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from mess3_common import T, CORNERS, FG, MUTED, update, rgb, to_plane

fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), facecolor="none")


def frame(ax, title):
    ax.set_facecolor("none")
    ax.plot(*np.vstack([CORNERS, CORNERS[:1]]).T, color=MUTED, lw=1.2, zorder=1)
    for k, (cx, cy) in enumerate(CORNERS):
        dx, dy = [(-0.06, -0.05), (0.06, -0.05), (0, 0.05)][k]
        style.tex(ax, cx + dx, cy + dy, rf"$s_{k + 1}$", color=FG, fontsize=20, ha="center", va="center")
    ax.set_title(title, color=FG, fontsize=18, pad=18)
    ax.set_xlim(-0.1, 1.1); ax.set_ylim(-0.1, 0.95); ax.set_aspect("equal"); ax.axis("off")


# Left: the tree of beliefs after up to 4 tokens
ax = axes[0]
frame(ax, "after 1, 2, 3, 4 tokens")
level = [np.ones(3) / 3]
sizes = [100, 80, 50, 26, 12]
ax.scatter(*to_plane(level[0]), s=sizes[0], color=FG, zorder=3)
for depth in range(1, 5):
    nxt = []
    for eta in level:
        for k in range(3):
            child = update(eta, k)
            ax.plot(*np.array([to_plane(eta), to_plane(child)]).T, color=MUTED, lw=1.0 / depth, alpha=0.5, zorder=2)
            nxt.append(child)
    level = nxt
    pts = np.array(level)
    ax.scatter(*to_plane(pts).T, s=sizes[depth], c=rgb(pts), zorder=3, linewidths=0)
ax.text(0.5, 0.36, "start", color=FG, fontsize=13, ha="center")

# Right: the beliefs along a long sequence
ax = axes[1]
frame(ax, "along a sequence of 30,000 tokens")
rng = np.random.default_rng(0)
P = T.sum(axis=0)
eta, s, pts = np.ones(3) / 3, 0, []
for t in range(30_100):
    joint = T[:, s, :].ravel()                      # Pr(token, next state | s)
    z = rng.choice(9, p=joint)
    k, s = divmod(z, 3)
    eta = update(eta, k)
    if t >= 100:                                    # drop the first steps
        pts.append(eta)
pts = np.array(pts)
ax.scatter(*to_plane(pts).T, s=4, c=rgb(pts), linewidths=0, rasterized=True, zorder=3)

fig.tight_layout(w_pad=4)
style.save(fig, "belief_mess3")
