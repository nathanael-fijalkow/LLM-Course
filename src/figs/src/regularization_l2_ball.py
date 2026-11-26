"""Draw src/figs/regularization_l2_ball.svg: ridge, geometrically.

The same loss as regularization_l1_ball.py and the L2 ball theta_1^2 + theta_2^2 <= 1. The ball is round, so the
smallest level set that touches it does so away from the axes: both coordinates stay nonzero.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from regularization_common import draw_geometry, BLUE, ORANGE, MUTED

fig, ax, star = draw_geometry("l2")
ax.text(star[0] + 0.15, star[1] - 0.6, "solution:\nboth nonzero", color=ORANGE, fontsize=16)
ax.text(-1.5, -1.45, r"$\theta_1^2 + \theta_2^2 \leq 1$", color=BLUE, fontsize=17)
ax.text(1.1, -0.85, "level sets\nof the loss", color=MUTED, fontsize=15, va="top")
print("constrained minimum on the L2 ball:", star.round(3))
style.save(fig, "regularization_l2_ball")
