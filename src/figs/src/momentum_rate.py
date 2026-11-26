"""Draw src/figs/momentum_rate.svg: steps needed on a quadratic, gradient descent versus momentum.

With the best constant step, gradient descent shrinks the error by (kappa - 1) / (kappa + 1) per step;
momentum with the best eta and beta by (sqrt(kappa) - 1) / (sqrt(kappa) + 1). The number of steps to divide
the error by 10^6 grows like kappa for gradient descent and like sqrt(kappa) for momentum. The curves are
measured: both methods run with their optimal parameters on f = (x^2 + kappa y^2) / 2 from (1, 1). For
momentum this takes a little more than log(10^6) / -log(rate) steps, since with the optimal beta the error
decays like t * rate^t (the iteration matrix has a repeated eigenvalue).
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue, yellow = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#b58900"
plt.rcParams.update({"font.size": 14, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

GOAL = np.log(1e6)


def steps(rate):
    return GOAL / -np.log(rate)


def gd_rate(k):
    return (k - 1) / (k + 1)


def momentum_rate(k):
    return (np.sqrt(k) - 1) / (np.sqrt(k) + 1)


def simulate(kappa, method, tol=1e-6):
    """Steps for the error of (1, 1) on diag(1, kappa) to drop below tol, with the optimal parameters."""
    lam = np.array([1.0, kappa])
    x, v = np.ones(2), np.zeros(2)
    if method == "gd":
        eta, beta = 2 / (1 + kappa), 0.0
    else:
        eta, beta = 4 / (1 + np.sqrt(kappa)) ** 2, momentum_rate(kappa) ** 2
    for n in range(1, 100000):
        v = beta * v + lam * x
        x = x - eta * v
        if np.abs(x).max() < tol:
            return n


kappa = np.r_[np.geomspace(2, 1e4, 40), 25.0]; kappa.sort()
measured = {m: np.array([simulate(k, m) for k in kappa]) for m in ("gd", "momentum")}
fig, ax = plt.subplots(figsize=(11, 3.6), facecolor="none")
ax.plot(kappa, measured["gd"], color=yellow, lw=2.5, label=r"gradient descent, rate $\frac{\kappa-1}{\kappa+1}$")
ax.plot(kappa, measured["momentum"], color=blue, lw=2.5, label=r"momentum, rate $\frac{\sqrt{\kappa}-1}{\sqrt{\kappa}+1}$")
for k in (25, 1e4):
    for m, c in (("gd", yellow), ("momentum", blue)):
        n = simulate(k, m)
        ax.scatter([k], [n], color=c, s=50, zorder=3, edgecolor=fg)
        ax.text(k * 1.15, n, f"{n:,.0f}", color=c, fontsize=14, va="top" if k == 1e4 and c == blue else "bottom")
ax.axvline(25, color=muted, lw=1, ls=":")
ax.text(25 * 1.1, 3, r"$\kappa = 25$", color=muted, fontsize=14)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlim(2, 2.5e4)
ax.set_xlabel(r"condition number $\kappa = \lambda_{\max} / \lambda_{\min}$")
ax.set_ylabel(r"steps to divide the error by $10^6$", fontsize=13)
ax.set_facecolor("none")
ax.grid(alpha=0.2)
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, fontsize=14, labelcolor=fg, loc="upper left")
fig.tight_layout()
for k in (25, 1e4):
    print(f"kappa = {k:g}: formula {steps(gd_rate(k)):.0f} vs {steps(momentum_rate(k)):.0f} steps, "
          f"simulated {simulate(k, 'gd')} vs {simulate(k, 'momentum')}")
style.save(fig, "momentum_rate")
