"""Draw src/figs/regularization_l1_ball.svg: the lasso, geometrically.

The level sets of the loss around its unregularized minimum, and the L1 ball |theta_1| + |theta_2| <= 1. The
smallest level set that touches the ball touches it at a corner, where theta_1 = 0 (see regularization_common.py).
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from regularization_common import draw_geometry, BLUE, ORANGE, MUTED

fig, ax, star = draw_geometry("l1")
ax.text(star[0] + 0.25, star[1] + 0.05, "solution:\n" + r"$\theta_1 = 0$", color=ORANGE, fontsize=16)
ax.text(-1.5, -1.45, r"$|\theta_1| + |\theta_2| \leq 1$", color=BLUE, fontsize=17)
ax.text(1.1, -0.85, "level sets\nof the loss", color=MUTED, fontsize=15, va="top")
print("constrained minimum on the L1 ball:", star.round(3))
style.save(fig, "regularization_l1_ball")
