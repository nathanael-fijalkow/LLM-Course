"""Draw src/figs/steering_vs_probe.svg: why the probe direction is a poor steering vector (Section 9.6).

Two Gaussian classes with means mu_-, mu_+ and a shared covariance Sigma, elongated along a direction that has
nothing to do with the concept. The probe (best linear classifier) has weight w ~ (mu_+ - mu_-) Sigma^{-1},
tilted away from the noise. Translating the negative class by mu_+ - mu_- lands exactly on the positive class;
translating it along w by the same probe score lands elsewhere, on the same side of the decision boundary.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, GREEN, RED = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900", "#dc322f"

theta = np.deg2rad(32)                                  # direction of the within-class noise
s1, s2 = 1.1, 0.2                                     # standard deviations along / across the noise
R = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
Sigma = R @ np.diag([s1 ** 2, s2 ** 2]) @ R.T
mu_m, mu_p = np.array([-1.5, 0.0]), np.array([1.5, 0.0])
delta = mu_p - mu_m
w = delta @ np.linalg.inv(Sigma)                        # probe weight, row-vector convention
w_hat = w / np.linalg.norm(w)
L = (w @ delta) / np.linalg.norm(w)                     # step along w_hat with the same probe score as delta
ghost = mu_m + L * w_hat

fig, ax = plt.subplots(figsize=(11, 3.75), facecolor="none")
ax.set_facecolor("none"); ax.axis("off"); ax.set_aspect("equal")
rng = np.random.default_rng(1)


def cloud(mu, color, ls="-", samples=True, alpha=0.18):
    for k in (1, 2):
        ax.add_patch(Ellipse(mu, 2 * k * s1, 2 * k * s2, angle=np.rad2deg(theta), fc=color if k == 2 else "none",
                             alpha=alpha if k == 2 else 1, ec="none", zorder=1))
        ax.add_patch(Ellipse(mu, 2 * k * s1, 2 * k * s2, angle=np.rad2deg(theta), fc="none", ec=color,
                             lw=2 if k == 2 else 1, ls=ls, zorder=2))
    if samples:
        pts = rng.multivariate_normal(mu, Sigma, 45)
        ax.scatter(pts[:, 0], pts[:, 1], s=9, color=color, alpha=0.8, zorder=2, lw=0)


cloud(mu_m, ORANGE)
cloud(mu_p, BLUE)
cloud(ghost, RED, ls="--", samples=False, alpha=0.08)

# decision boundary: orthogonal to w, through the midpoint
mid = (mu_m + mu_p) / 2
tb = np.array([-w_hat[1], w_hat[0]])
ax.plot(*np.array([mid - 2.3 * tb, mid + 2.3 * tb]).T, color=MUTED, lw=1.5, ls=(0, (5, 4)), zorder=1)
p = mid + 2.3 * tb
ax.text(p[0], p[1] + 0.08, "decision boundary", color=MUTED, fontsize=15, ha="center", va="bottom")


def arrow(a, b, color, ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=24, lw=3, color=color, ls=ls, zorder=4,
                                 shrinkA=0, shrinkB=0))


arrow(mu_m, mu_p, GREEN)
arrow(mu_m, ghost, RED)
for mu, c in [(mu_m, ORANGE), (mu_p, BLUE), (ghost, RED)]:
    ax.plot(*mu, "o", color=c, ms=8, mec=FG, mew=1.2, zorder=5)

style.tex(ax, mu_m[0] - 0.2, mu_m[1] + 0.1, r"$\mu_-$", color=FG, fontsize=24, ha="right", va="bottom")
style.tex(ax, mu_p[0] + 0.15, mu_p[1] + 0.1, r"$\mu_+$", color=FG, fontsize=24, ha="left", va="bottom")
style.tex(ax, 0.4, 0.12, r"$\mu_+ - \mu_-$", color=GREEN, fontsize=22, ha="center", va="bottom")
q = mu_m + 0.5 * (ghost - mu_m)
style.tex(ax, q[0] - 0.12, q[1] - 0.05, r"$w$", color=RED, fontsize=24, ha="right", va="top")

# what each arrow does, on the right
X = 4.4
kw = dict(fontsize=18, ha="left", va="center", linespacing=1.4)
ax.text(X, 1.35, "add $\\mu_+ - \\mu_-$: lands\non the positive class", color=GREEN, **kw)
ax.text(X, -0.95, "add a step along $w$ with the\nsame probe score: shifted\nalong the noise (dashed),\nnot the positive class", color=RED, **kw)
ax.text(X, 2.35, r"probe: $w \propto (\mu_+ - \mu_-)\,\Sigma^{-1}$", color=FG, **kw)
ax.text(-3.0, 0.75, "negative class", color=ORANGE, fontsize=17, ha="center")
ax.text(2.6, -0.75, "positive class", color=BLUE, fontsize=17, ha="center")

ax.set_xlim(-4.0, 9.6); ax.set_ylim(-2.3, 2.6)
style.save(fig, "steering_vs_probe")
