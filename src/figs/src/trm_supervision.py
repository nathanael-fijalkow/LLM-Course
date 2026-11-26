"""Draw src/figs/trm_supervision.svg: deep supervision, the outer loop of HRM and TRM.

The same pair (y, z) is improved by successive supervision steps, up to N_sup = 16. Each step runs the recursion
of trm_recursion.svg, computes the loss of its answer, takes one optimizer step, and passes (y, z) on detached from
the computation graph (the red cuts), so that the gradient never goes back to earlier steps. A halting head q
learns to predict whether the answer is already correct, which lets training move on to another example.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import style

fg, muted, box, blue, orange, green, red = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900", "#dc322f"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(13, 3.9), facecolor="none")
ax.set_xlim(-0.6, 13.2)
ax.set_ylim(-0.4, 3.6)
ax.axis("off")
steps = [1, 2, 3, None, 16]
X = [0.9, 3.6, 6.3, 8.6, 10.9]
for x, s in zip(X, steps):
    if s is None:
        style.tex(ax, x, 1.6, r"$\cdots$", ha="center", va="center", fontsize=24)
        continue
    ax.add_patch(FancyBboxPatch((x - 0.95, 1.2), 1.9, 0.8, boxstyle="round,pad=0,rounding_size=0.08", fc=box,
                                ec=orange, lw=2))
    ax.text(x, 1.6, f"recursion\nstep {s}", ha="center", va="center", fontsize=13, color=fg)
    # answer, loss and optimizer step
    ax.add_patch(FancyArrowPatch((x, 2.0), (x, 2.55), arrowstyle="-|>", mutation_scale=12, color=muted, lw=1.5,
                                 shrinkA=0, shrinkB=0))
    style.tex(ax, x, 2.85, r"$\hat y_{%d}$, loss, update $\theta$" % s if s != 16 else r"$\hat y_{16}$, loss, update $\theta$",
              ha="center", va="center", fontsize=13, color=fg)
    style.tex(ax, x, 3.3, r"halt if $q > 0$", ha="center", va="center", fontsize=12, color=muted)
    # x enters every step
    ax.add_patch(FancyArrowPatch((x, 0.45), (x, 1.2), arrowstyle="-|>", mutation_scale=12, color=green, lw=1.5,
                                 shrinkA=0, shrinkB=0))
    style.tex(ax, x, 0.25, r"$x$", ha="center", va="center", fontsize=16, color=green)
# (y, z) passed on, detached
for a, b in zip(X[:-1], X[1:]):
    xa, xb = a + 0.95, b - 0.95 if b not in (8.6,) else b - 0.35
    if a == 8.6:
        xa = a + 0.35
    ax.add_patch(FancyArrowPatch((xa, 1.6), (xb, 1.6), arrowstyle="-|>", mutation_scale=12, color=muted, lw=1.5,
                                 shrinkA=0, shrinkB=0))
    mid = (xa + xb) / 2
    ax.plot([mid - 0.08, mid + 0.08], [1.38, 1.82], color=red, lw=3)
    style.tex(ax, mid, 1.05, r"$(y, z)$", ha="center", va="center", fontsize=13, color=muted)
style.tex(ax, -0.45, 1.6, r"$(y_0, z_0)$", ha="center", va="center", fontsize=13, color=muted)
ax.add_patch(FancyArrowPatch((-0.05, 1.6), (X[0] - 0.95, 1.6), arrowstyle="-|>", mutation_scale=12, color=muted, lw=1.5,
                             shrinkA=0, shrinkB=0))
ax.text(12.6, 1.6, "detached:\nno gradient\nbetween\nsteps", ha="center", va="center", fontsize=12, color=red)
style.save(fig, "trm_supervision")
