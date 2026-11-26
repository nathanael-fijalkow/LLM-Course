"""Draw src/figs/momentum_along.svg: momentum along a consistent direction.

The gradient is the same at every step (a long, gentle slope). The momentum m_{t+1} = beta m_t + g
adds up the past gradients, 1 + beta + ... + beta^t, and tends to g / (1 - beta) = 10 g for beta = 0.9:
momentum takes steps ten times larger than gradient descent with the same learning rate.
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue = "#eee8d5", "#93a1a1", "#586e75", "#268bd2"
plt.rcParams.update({"font.size": 14, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

beta, T = 0.9, 30
t = np.arange(1, T + 1)
g = np.ones(T)
v = np.zeros(T)
for k in range(T):
    v[k] = (beta * v[k - 1] if k else 0.0) + g[k]

fig, ax = plt.subplots(figsize=(11, 3.4), facecolor="none")
ax.bar(t - 0.2, g, width=0.4, color=muted, label=r"gradient $g_t$ (gradient descent steps by $\eta\, g_t$)")
ax.bar(t + 0.2, v, width=0.4, color=blue, label=r"momentum $m_t$ (the step is $\eta\, m_t$)")
ax.axhline(1 / (1 - beta), color=fg, lw=1.5, ls="--")
ax.text(T + 0.8, 1 / (1 - beta), r"$\frac{g}{1-\beta} = 10\,g$", color=fg, fontsize=17, va="center")
ax.set_xlim(0, T + 0.8)
ax.set_ylim(0, 11)
ax.set_xlabel("step $t$")
ax.set_facecolor("none")
ax.grid(alpha=0.2, axis="y")
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, fontsize=13, labelcolor=fg, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
fig.tight_layout()
print("momentum after", T, "steps:", v[-1].round(2))
style.save(fig, "momentum_along")
