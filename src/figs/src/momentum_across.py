"""Draw src/figs/momentum_across.svg: momentum across a narrow valley.

Across the valley, gradient descent overshoots and the gradient changes sign at every step. The momentum
m_{t+1} = beta m_t + g_t then adds terms of alternating signs, g - beta g + beta^2 g - ..., and settles
at +-g / (1 + beta), about half the gradient for beta = 0.9: the zigzag is damped. (Idealized: in a real
valley, the gradient across also shrinks as the iterates get closer to the floor.)
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue = "#eee8d5", "#93a1a1", "#586e75", "#268bd2"
plt.rcParams.update({"font.size": 14, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

beta, T = 0.9, 30
t = np.arange(1, T + 1)
g = (-1.0) ** (t + 1)
v = np.zeros(T)
for k in range(T):
    v[k] = (beta * v[k - 1] if k else 0.0) + g[k]

fig, ax = plt.subplots(figsize=(11, 3.4), facecolor="none")
ax.bar(t - 0.2, g, width=0.4, color=muted, label=r"gradient across the valley, alternating")
ax.bar(t + 0.2, v, width=0.4, color=blue, label=r"momentum across the valley")
a = 1 / (1 + beta)
for s in (1, -1):
    ax.axhline(s * a, color=fg, lw=1.5, ls="--")
ax.axhline(0, color=grid, lw=1)
ax.text(T + 0.8, a, r"$\frac{g}{1+\beta} \approx 0.53\,g$", color=fg, fontsize=17, va="center")
ax.text(T + 0.8, -a, r"$-\frac{g}{1+\beta}$", color=fg, fontsize=17, va="center")
ax.set_xlim(0, T + 0.8)
ax.set_ylim(-1.25, 1.6)
ax.set_xlabel("step $t$")
ax.set_facecolor("none")
ax.grid(alpha=0.2, axis="y")
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
ax.legend(frameon=False, fontsize=13, labelcolor=fg, loc="upper right", ncol=2)
fig.tight_layout()
print("momentum at the last two steps:", v[-2:].round(3))
style.save(fig, "momentum_across")
