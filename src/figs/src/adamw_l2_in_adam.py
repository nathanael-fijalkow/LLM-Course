"""Draw src/figs/adamw_l2_in_adam.svg: L2 regularization inside Adam (see adamw_common.py).

The decay term lambda * theta is added to the gradient, then divided by Adam's estimate of the gradient scale:
the weight with small gradients is pulled to 0 within about 2,000 steps, the weight with large gradients
hardly moves.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from adamw_common import draw, FG

fig, ax = draw(decoupled=False)
ax.legend(frameon=False, fontsize=14, labelcolor=FG, loc="center right")
fig.tight_layout()
style.save(fig, "adamw_l2_in_adam")
