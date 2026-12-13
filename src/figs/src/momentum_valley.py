"""Draw src/figs/momentum_valley.svg: a ball rolling down a narrow valley, seen from above.

The valley is f(x, y) = -x + y^2 / 2: it goes down along x with a constant slope, and its walls rise
across y. Both methods use the same step eta = 0.19. Momentum (beta = 0.9) reaches the speed
0.19 / (1 - beta) = 1.9 along the valley and goes about 40 down the valley in 30 steps; gradient descent
moves 0.19 per step and needs about 7 times more steps to go as far. The heavy ball, whose momentum
averages the alternating gradients across, only swings slowly from side to side and the swings die out.
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, teal, blue = "#eee8d5", "#93a1a1", "#2aa198", "#268bd2"

T, beta, y0 = 30, 0.9, 0.9


def grad(p):
    return np.array([-1.0, p[1]])


def run(eta, b, T):
    p, v, out = np.array([0.0, y0]), np.zeros(2), [np.array([0.0, y0])]
    for _ in range(T):
        v = b * v + grad(p)
        p = p - eta * v
        out.append(p.copy())
    return np.array(out)


mom = run(0.19, beta, T)
T_gd = int(np.ceil(mom[-1, 0] / 0.19))      # plain steps to go as far: 0.19 per step along the valley
gd = run(0.19, 0.0, T_gd)
L = mom[-1, 0] + 2

fig, axes = plt.subplots(2, 1, figsize=(13, 4.6), facecolor="none", sharex=True)
for ax, path, colour, size, label in [
        (axes[0], gd, muted, 14, rf"gradient descent, $\eta = 0.19$: {T_gd} steps to go as far"),
        (axes[1], mom, blue, 40, rf"momentum, $\beta = 0.9$, $\eta = 0.19$: {T} steps, it swings gently and the swings die out")]:
    for k, w in enumerate(np.linspace(1.25, 0.25, 6)):      # the walls: darker towards the floor
        ax.fill_between([-1, L + 1], -w, w, color=teal, alpha=0.10, lw=0)
    ax.axhline(0, color=muted, lw=1, ls=":")
    ax.plot(path[:, 0], path[:, 1], color=colour, lw=1.5, alpha=0.7)
    ax.scatter(path[:-1, 0], path[:-1, 1], s=size, color=colour, alpha=0.6, zorder=3, lw=0)
    ax.scatter(path[-1:, 0], path[-1:, 1], s=110, color=colour, edgecolor=fg, lw=1.5, zorder=4)
    ax.text(-1, 1.45, label, color=fg, fontsize=16, ha="left", va="bottom")
    ax.set_xlim(-1.5, L + 1)
    ax.set_ylim(-1.3, 2.0)
    ax.axis("off")
axes[1].annotate("", xy=(L * 0.62, -1.75), xytext=(L * 0.38, -1.75), annotation_clip=False,
                 arrowprops=dict(arrowstyle="->", color=muted, lw=1.5))
axes[1].text(L * 0.5, -2.05, "down the valley", color=muted, fontsize=14, ha="center", va="top")
fig.subplots_adjust(hspace=0.05)
print("momentum:", T, "steps, x =", mom[-1, 0].round(1), "; gradient descent:", T_gd, "steps, x =", gd[-1, 0].round(1))
style.save(fig, "momentum_valley")
