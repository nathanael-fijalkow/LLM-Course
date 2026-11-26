"""Draw src/figs/adamw_decoupled.svg: decoupled weight decay, AdamW (see adamw_common.py).

The decay multiplies the weights by 1 - eta * lambda after the Adam step: both weights shrink like
(1 - eta * lambda)^t (dashed), whatever the size of their gradients.
"""
import numpy as np
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from adamw_common import draw, FG, LR, LAM, T

fig, ax = draw(decoupled=True)
steps = np.arange(T + 1)
ax.plot(steps, (1 - LR * LAM) ** steps, color=FG, lw=1.5, ls="--", label=r"$(1 - \eta\lambda)^t$")
ax.legend(frameon=False, fontsize=14, labelcolor=FG, loc="upper right")
fig.tight_layout()
style.save(fig, "adamw_decoupled")
