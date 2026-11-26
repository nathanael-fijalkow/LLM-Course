"""Shared code of the regularization figures: the same loss and the same dataset for L1 and L2, so that the
figures can be compared.

Geometry: a quadratic loss in two weights, with its unregularized minimum THETA_HAT and elliptic level sets,
and the ball of radius 1 of the penalty. The constrained minimum is where the smallest level set touches the
ball. Path: least squares on 100 examples with 8 standardized, correlated features, 4 of them useful, solved
for a range of lambda: the lasso by coordinate descent (soft thresholding), ridge in closed form.
"""
import numpy as np
import matplotlib.pyplot as plt

FG, MUTED, GRID, BLUE, ORANGE = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16"
COLOURS = ["#268bd2", "#cb4b16", "#859900", "#93a1a1", "#93a1a1", "#d33682", "#93a1a1", "#93a1a1"]
plt.rcParams.update({"font.size": 14, "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG,
                     "ytick.color": FG, "axes.edgecolor": GRID})

THETA_HAT = np.array([1.5, 1.8])
_c, _s = np.cos(-0.7), np.sin(-0.7)
_R = np.array([[_c, -_s], [_s, _c]])
A = _R @ np.diag([1.0, 5.0]) @ _R.T                # Hessian of the loss: elongated, rotated level sets


def loss(P):
    D = P - THETA_HAT.reshape((2,) + (1,) * (P.ndim - 1))
    return np.einsum("i...,ij,j...->...", D, A, D)


def ball(kind):
    phi = np.linspace(0, 2 * np.pi, 4001)
    pts = np.c_[np.cos(phi), np.sin(phi)]
    if kind == "l1":
        pts = pts / (np.abs(pts[:, 0]) + np.abs(pts[:, 1]))[:, None]
    return pts


def draw_geometry(kind):
    """The level sets of the loss and the ball of the penalty; returns the figure and the constrained minimum."""
    fig, ax = plt.subplots(figsize=(6.4, 5.4), facecolor="none")
    g = np.linspace(-1.6, 2.8, 300)
    G = np.stack(np.meshgrid(g, g))
    b = ball(kind)
    star = b[np.argmin(loss(b.T))]
    ax.fill(b[:, 0], b[:, 1], color=BLUE, alpha=0.3, lw=0)
    ax.plot(b[:, 0], b[:, 1], color=BLUE, lw=2)
    levels = loss(star.reshape(2, 1)).item() * np.array([0.08, 0.3, 0.6, 1.0])
    ax.contour(G[0], G[1], loss(G), levels=levels, colors=[MUTED, MUTED, MUTED, ORANGE], linewidths=[1, 1, 1, 2.5])
    ax.scatter(*THETA_HAT, color=FG, s=50, zorder=3)
    ax.text(THETA_HAT[0] + 0.1, THETA_HAT[1] + 0.08, r"$\hat\theta$", color=FG, fontsize=20)
    ax.scatter(*star, color=ORANGE, s=90, zorder=4, edgecolor=FG)
    ax.axhline(0, color=GRID, lw=1)
    ax.axvline(0, color=GRID, lw=1)
    ax.set_xlim(-1.6, 2.6)
    ax.set_ylim(-1.6, 2.5)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$\theta_1$", fontsize=18)
    ax.set_ylabel(r"$\theta_2$", fontsize=18)
    ax.set_facecolor("none")
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig, ax, star


def dataset(seed=0, n=100, p=8):
    rng = np.random.default_rng(seed)
    C = 0.5 ** np.abs(np.subtract.outer(np.arange(p), np.arange(p)))     # correlated features
    X = rng.standard_normal((n, p)) @ np.linalg.cholesky(C).T
    X = (X - X.mean(0)) / X.std(0)
    beta = np.array([3.0, -2.0, 1.5, 0.0, 0.0, 1.0, 0.0, 0.0])
    y = X @ beta + 2.0 * rng.standard_normal(n)
    return X, y - y.mean(), beta


def lasso_path(X, y, lams, sweeps=500):
    n, p = X.shape
    w, out = np.zeros(p), []
    for lam in sorted(lams, reverse=True):          # warm starts, from the largest lambda
        for _ in range(sweeps):
            for j in range(p):
                r = y - X @ w + X[:, j] * w[j]
                rho = X[:, j] @ r / n
                w[j] = np.sign(rho) * max(abs(rho) - lam, 0.0) / (X[:, j] @ X[:, j] / n)
        out.append(w.copy())
    return np.array(out[::-1])


def ridge_path(X, y, lams):
    n, p = X.shape
    return np.array([np.linalg.solve(X.T @ X / n + lam * np.eye(p), X.T @ y / n) for lam in lams])


def draw_path(lams, W, beta):
    fig, ax = plt.subplots(figsize=(11, 3.9), facecolor="none")
    for j in range(W.shape[1]):
        ax.plot(lams, W[:, j], color=COLOURS[j], lw=2.5 if beta[j] else 1.3, alpha=1 if beta[j] else 0.8)
    ax.axhline(0, color=GRID, lw=1)
    ax.plot([], [], color=FG, lw=2.5, label="the 4 useful features")
    ax.plot([], [], color=MUTED, lw=1.3, label="the 4 useless features")
    ax.legend(frameon=False, fontsize=14, labelcolor=FG, loc="center left", bbox_to_anchor=(0.0, 0.2))
    ax.set_xscale("log")
    ax.set_xlabel(r"penalty $\lambda$ (stronger to the right)")
    ax.set_ylabel("coefficients")
    ax.set_facecolor("none")
    ax.grid(alpha=0.2)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig, ax
