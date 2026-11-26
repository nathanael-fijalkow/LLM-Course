"""Draw src/figs/ssm_circuit.svg: one step of a linear state space model as a circuit.

The input x_t (dimension d) is written into the state through B and added to the kept part A h_{t-1} of the
previous state, which comes back through a delay of one step. The new state h_t (dimension N) is read through C,
and the skip connection D x_t is added to give the output y_t.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(13, 4.6), facecolor="none")
ax.set_xlim(0, 12.2)
ax.set_ylim(0.0, 5.05)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, note=None, note_above=False, size=23):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=box, ec=edge, lw=2))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size)
    if note:
        ax.text(xc, yc + (h / 2 + 0.28) * (1 if note_above else -1), note, ha="center", va="center",
                fontsize=20, color=edge)


def arrow(p, q, color=muted, label=None, above=True):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=16, color=color, lw=2, shrinkA=0, shrinkB=0))
    if label:
        style.tex(ax, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + (0.25 if above else -0.25), label,
                  ha="center", va="center", fontsize=20, color=muted)


def line(xs, ys):
    ax.plot(xs, ys, color=muted, lw=2, solid_capstyle="round")


def adder(xc, yc):
    ax.add_patch(Circle((xc, yc), 0.3, fc=box, ec=fg, lw=2))
    style.tex(ax, xc, yc, r"$+$", ha="center", va="center", fontsize=24)


Y, Y_TOP, Y_BOT, R = 2.5, 4.15, 0.95, 0.3
SPLIT, ADD1, NODE, ADD2 = 1.15, 4.0, 6.9, 10.0

# input and split
style.tex(ax, 0.45, Y, r"$x_t$", ha="center", va="center", fontsize=30)
line([0.8, SPLIT], [Y, Y])
ax.scatter([SPLIT], [Y], s=30, color=muted, zorder=3)
# write into the state
arrow((SPLIT, Y), (1.75, Y))
rbox(2.35, Y, 1.2, 0.75, blue, r"$B$", "write")
arrow((2.95, Y), (ADD1 - R, Y))
adder(ADD1, Y)
# new state, then read
arrow((ADD1 + R, Y), (7.6, Y), label=r"$h_t \in \mathbb{R}^N$")
ax.scatter([NODE], [Y], s=30, color=muted, zorder=3)
rbox(8.2, Y, 1.2, 0.75, orange, r"$C$", "read")
arrow((8.8, Y), (ADD2 - R, Y))
adder(ADD2, Y)
arrow((ADD2 + R, Y), (11.0, Y))
style.tex(ax, 11.45, Y, r"$y_t$", ha="center", va="center", fontsize=30)
# feedback: the state waits one step, then A_t keeps part of it
line([NODE, NODE], [Y, Y_TOP])
arrow((NODE, Y_TOP), (6.55, Y_TOP))
rbox(6.0, Y_TOP, 1.1, 0.7, muted, r"$\mathrm{delay}$", size=20)
arrow((5.45, Y_TOP), (4.5, Y_TOP), label=r"$h_{t-1}$")
rbox(4.0, Y_TOP, 1.0, 0.7, green, r"$A$", "keep", note_above=True)
arrow((ADD1, Y_TOP - 0.35), (ADD1, Y + R))
# skip connection
line([SPLIT, SPLIT], [Y, Y_BOT])
arrow((SPLIT, Y_BOT), (5.5, Y_BOT))
rbox(6.0, Y_BOT, 1.0, 0.65, muted, r"$D$", "skip", size=21)
line([6.5, ADD2], [Y_BOT, Y_BOT])
arrow((ADD2, Y_BOT), (ADD2, Y - R))
style.save(fig, "ssm_circuit")
