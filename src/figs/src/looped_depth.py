"""Draw src/figs/looped_depth.svg: a standard Transformer next to a looped one.

Left: L distinct blocks, each used once: depth and parameters grow together. Right: a prelude embeds the input
into e, one recurrent block is applied r times to a state s, with e added again at every step (input injection),
and a coda turns the last state into the output. The depth r is chosen at run time; the parameters do not grow.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(12, 5.2), facecolor="none")
ax.set_xlim(0, 12.4)
ax.set_ylim(-0.75, 6.1)
ax.axis("off")


def rbox(xc, yc, w, h, edge, text, face=box, size=15, alpha=1.0):
    ax.add_patch(FancyBboxPatch((xc - w / 2, yc - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                                fc=face, ec=edge, lw=2, alpha=alpha))
    style.tex(ax, xc, yc, text, ha="center", va="center", fontsize=size, alpha=alpha)


def arrow(p, q, color=muted, rad=0.0, lw=2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=15, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


# left: a standard stack of L distinct blocks
XL = 2.3
ax.text(XL, 5.85, "standard Transformer", ha="center", va="center", fontsize=16, color=fg)
ys = [0.35, 1.25, 2.15, 3.25, 4.15, 5.05]
labels = [r"$\mathrm{embed}$", r"$\mathrm{block}\ 1$", r"$\mathrm{block}\ 2$", r"$\vdots$", r"$\mathrm{block}\ L$",
          r"$\mathrm{output}$"]
for y, lab in zip(ys, labels):
    if lab == r"$\vdots$":
        ax.scatter([XL] * 3, [y - 0.4, y - 0.15, y + 0.1], s=12, color=fg)
        continue
    rbox(XL, y, 2.0, 0.6, blue if "block" in lab else muted, lab)
for a, b in zip(ys[:-1], ys[1:]):
    if a == 2.15 or b == 3.25:
        continue
    arrow((XL, a + 0.3), (XL, b - 0.3))
ax.text(XL, -0.5, r"$L$ blocks, $L$ sets of weights", ha="center", va="center", fontsize=14, color=muted)

# right: prelude, recurrent core with input injection, coda
XR = 8.6
ax.text(XR, 5.85, "looped Transformer", ha="center", va="center", fontsize=16, color=fg)
rbox(XR, 0.35, 2.2, 0.6, green, r"$\mathrm{prelude}\ P$")
style.tex(ax, XR + 1.55, 0.35, r"$e = P(x)$", ha="left", va="center", fontsize=15, color=green)
rbox(XR, 2.7, 2.6, 1.1, orange, r"$s_{i} = R(s_{i-1},\ e)$", size=16)
rbox(XR, 5.05, 2.2, 0.6, green, r"$\mathrm{coda}\ C$")
arrow((XR, 0.65), (XR, 2.15))
arrow((XR, 3.25), (XR, 4.75))
# the loop
arrow((XR + 1.3, 3.0), (XR + 1.3, 2.4), color=orange, rad=-1.6, lw=2.2)
style.tex(ax, XR + 2.55, 2.7, r"$\times\, r$", ha="center", va="center", fontsize=20, color=orange)
# input injection
arrow((XR - 1.1, 0.35), (XR - 1.3, 2.55), color=green, rad=-0.45)
ax.text(XR - 2.55, 1.45, "input\ninjection", ha="center", va="center", fontsize=13, color=green)
ax.text(XR, -0.5, r"same weights at every step, $r$ chosen at run time", ha="center", va="center", fontsize=14,
        color=muted)
style.save(fig, "looped_depth")
