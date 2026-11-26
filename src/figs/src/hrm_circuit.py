"""Draw src/figs/hrm_circuit.svg: the Hierarchical Reasoning Model (Wang et al., 2025) as a circuit.

The embedded input x feeds the fast low-level module f_L, which updates z_L from z_L + z_H + x, n times per cycle
(its own loop). The slow high-level module f_H then updates z_H from z_H + z_L, once per cycle, and sends z_H back
to f_L. After T cycles, the output head reads z_H. Notation of the TRM paper: n low-level steps per cycle, T cycles
(HRM uses n = T = 2).
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 18, "text.color": fg})

fig, ax = plt.subplots(figsize=(13, 4.6), facecolor="none")
ax.set_xlim(0, 13.0)
ax.set_ylim(-0.1, 4.6)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, note=None, note_above=True, size=20):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=box, ec=edge, lw=2))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size)
    if note:
        ax.text(xc, yc + (h / 2 + 0.3) * (1 if note_above else -1), note, ha="center", va="center",
                fontsize=17, color=edge)


def arrow(p, q, color=muted, rad=0.0, label=None, dx=0.0, dy=0.25, lw=2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if label:
        style.tex(ax, (p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, label, ha="center", va="center",
                  fontsize=18, color=muted)


Y_H, Y_L, XC, W, H = 3.35, 1.05, 5.2, 4.4, 0.9
FX0, FX1, FY0, FY1 = XC - W / 2 - 0.35, XC + W / 2 + 1.45, 0.42, 3.98

# input
style.tex(ax, 0.55, Y_L, r"$x$", ha="center", va="center", fontsize=28)
arrow((0.85, Y_L), (XC - W / 2, Y_L))
# the two modules
rbox(XC, Y_H, W, H, blue, r"$z_H \leftarrow f_H(z_H + z_L)$")
ax.text(FX0 + 0.1, 4.3, "slow, high level: once per cycle", ha="left", va="center", fontsize=17, color=blue)
rbox(XC, Y_L, W, H, orange, r"$z_L \leftarrow f_L(z_L + z_H + x)$")
ax.text(XC, 0.14, "fast, low level: n times per cycle", ha="center", va="center", fontsize=17, color=orange)
# exchanges between the modules
arrow((XC - 0.9, Y_L + H / 2), (XC - 0.9, Y_H - H / 2), label=r"$z_L$", dx=-0.4, dy=0.0)
arrow((XC + 0.9, Y_H - H / 2), (XC + 0.9, Y_L + H / 2), label=r"$z_H$", dx=0.4, dy=0.0)
# the fast loop: n steps per cycle
arrow((XC + W / 2, Y_L + 0.2), (XC + W / 2, Y_L - 0.2), color=orange, rad=-1.8, lw=2.2)
style.tex(ax, XC + W / 2 + 0.85, Y_L, r"$\times\, n$", ha="center", va="center", fontsize=22, color=orange)
# the slow loop: T cycles, around both modules
ax.add_patch(FancyBboxPatch((FX0, FY0), FX1 - FX0, FY1 - FY0, boxstyle="round,pad=0,rounding_size=0.15",
                            fc="none", ec=blue, lw=1.8, ls=(0, (5, 4))))
style.tex(ax, FX1 + 0.2, FY0 + 0.35, r"$\times\, T$ cycles", ha="left", va="center", fontsize=20, color=blue)
# output head, after the T cycles
arrow((XC + W / 2, Y_H), (10.5, Y_H))
rbox(11.2, Y_H, 1.4, 0.75, green, r"$\mathrm{head}$", size=19)
arrow((11.9, Y_H), (12.45, Y_H))
style.tex(ax, 12.75, Y_H, r"$\hat y$", ha="center", va="center", fontsize=28)
style.save(fig, "hrm_circuit")
