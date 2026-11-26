"""Draw src/figs/momentum_slope.svg: a ball rolling down a long, gentle slope.

The gradient is the same at every point of the slope. Gradient descent moves by eta * g at every step:
equal steps. Momentum moves by eta * m_t, where m_t = (1 + beta + ... + beta^(t-1)) g grows towards
g / (1 - beta): the ball accelerates. Both rows show the positions after t = 0, 1, ..., 8 steps, on the
same scale, with eta * g = 1.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, box, blue = "#eee8d5", "#93a1a1", "#073642", "#268bd2"

beta, T, R = 0.9, 8, 0.42
slope = -0.12                                   # gentle: the height drops by 0.12 per unit of length
L = 31.0
v, s, mom = 0.0, 0.0, [0.0]
for t in range(T):
    v = beta * v + 1.0
    s += v
    mom.append(s)
gd = [float(t) for t in range(T + 1)]
normal = np.array([-slope, 1.0]) / np.hypot(1.0, slope)

fig, ax = plt.subplots(figsize=(13, 4.4), facecolor="none")
for row, (positions, colour, label) in enumerate([(gd, muted, "gradient descent: equal steps"),
                                                  (mom, blue, r"momentum, $\beta = 0.9$: the ball accelerates")]):
    y0 = -8.6 * row                             # vertical offset of the row
    x = np.array([-1.0, L])
    ground = np.c_[x, y0 + slope * x]
    ax.add_patch(Polygon(np.r_[ground, [[L, y0 + slope * L - 0.6], [-1.0, y0 + slope * L - 0.6]]],
                         closed=True, facecolor=box, edgecolor="none"))
    ax.plot(x, y0 + slope * x, color=muted, lw=2)
    for t, p in enumerate(positions):
        centre = np.array([p, y0 + slope * p]) + R * normal
        last = t == len(positions) - 1
        ax.add_patch(Circle(centre, R, facecolor=colour, edgecolor=fg if last else "none",
                            lw=1.5, alpha=1.0 if last else 0.25 + 0.6 * t / T, zorder=3))
        if t == T or (row == 1 and t in (1, 4)):
            ax.text(centre[0], centre[1] + 0.6, f"$t = {t}$", color=fg, ha="center", va="bottom", fontsize=14)
    ax.text(-1.0, y0 + 2.0, label, color=fg, fontsize=17, ha="left", va="bottom")
ax.set_xlim(-1.5, L + 0.5)
ax.set_ylim(-8.6 + slope * L - 0.8, 3.4)
ax.set_aspect("equal")
ax.axis("off")
print("positions after", T, "steps: gradient descent", gd[-1], "momentum", round(mom[-1], 1))
style.save(fig, "momentum_slope")
