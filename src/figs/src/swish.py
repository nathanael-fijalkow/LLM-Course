"""Draw src/figs/swish.svg: the Swish (SiLU) activation, x * sigmoid(x), with ReLU and the sigmoid gate.

For large positive x, the gate sigmoid(x) is close to 1 and Swish is close to x; for large negative x, the gate
is close to 0 and so is Swish. Near 0 the curve is smooth, with a small negative bump (minimum about -0.28
at x = -1.28).
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue, orange = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16"
plt.rcParams.update({"font.size": 15, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

x = np.linspace(-5, 4, 500)
sig = 1 / (1 + np.exp(-x))
swish = x * sig
fig, ax = plt.subplots(figsize=(6.4, 4.8), facecolor="none")
ax.plot(x, np.maximum(x, 0), color=muted, lw=2, ls="--", label=r"$\mathrm{ReLU}(x)$")
ax.plot(x, sig, color=orange, lw=2, ls=":", label=r"gate $\sigma(x)$")
ax.plot(x, swish, color=blue, lw=3, label=r"$\mathrm{Swish}(x) = x\,\sigma(x)$")
k = np.argmin(swish)
ax.scatter([x[k]], [swish[k]], color=blue, s=40, zorder=3)
ax.annotate(f"minimum {swish[k]:.2f}", xy=(x[k], swish[k]), xytext=(x[k] - 2.3, swish[k] - 0.9), color=fg, fontsize=13,
            arrowprops=dict(arrowstyle="->", color=muted))
ax.axhline(0, color=grid, lw=1)
ax.axvline(0, color=grid, lw=1)
ax.set_xlim(-5, 4)
ax.set_ylim(-1.5, 4)
ax.set_xlabel("$x$")
ax.set_facecolor("none")
ax.grid(alpha=0.2)
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, fontsize=14, labelcolor=fg, loc="upper left")
fig.tight_layout()
print("minimum of Swish:", swish[k].round(3), "at x =", x[k].round(2))
style.save(fig, "swish")
