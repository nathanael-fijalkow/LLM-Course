"""Draw src/figs/regularization_overfit.svg: overfitting, and what a penalty does.

Twelve noisy samples of sin(2 pi x) are fitted by a polynomial of degree 11, which has as many coefficients
as there are points. Least squares interpolates the noise: the curve passes through every point and
oscillates between them. With an L2 penalty on the coefficients (ridge, lambda = 0.03), the fit is smooth
and close to the true function.
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue, orange, green = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 14, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

rng = np.random.default_rng(3)
n, degree = 12, 11
x = np.linspace(0.02, 0.98, n) + rng.uniform(-0.02, 0.02, n)
y = np.sin(2 * np.pi * x) + 0.25 * rng.standard_normal(n)


def features(t):
    return np.polynomial.legendre.legvander(2 * t - 1, degree)


def fit(lam):
    X = features(x)
    return np.linalg.solve(X.T @ X + lam * np.eye(degree + 1), X.T @ y)


grid_x = np.linspace(0, 1, 400)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), facecolor="none", sharey=True)
for ax, lam, colour, title in [(axes[0], 1e-12, orange, r"no penalty: the curve fits the noise"),
                               (axes[1], 0.03, blue, r"with a penalty $\lambda \|\theta\|^2$: a smooth fit")]:
    w = fit(lam)
    ax.plot(grid_x, np.sin(2 * np.pi * grid_x), color=muted, lw=1.5, ls="--", label="true function")
    ax.plot(grid_x, features(grid_x) @ w, color=colour, lw=2.5, label="polynomial of degree 11")
    ax.scatter(x, y, s=50, color=fg, zorder=3, label="12 noisy samples")
    ax.set_title(title, color=fg, fontsize=15)
    ax.set_ylim(-2.2, 2.2)
    ax.set_xlabel("$x$")
    ax.set_facecolor("none")
    ax.grid(alpha=0.2)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    print(title, "| norm of the coefficients:", np.linalg.norm(w).round(1))
axes[0].legend(frameon=False, fontsize=12, labelcolor=fg, loc="lower left")
fig.tight_layout()
style.save(fig, "regularization_overfit")
