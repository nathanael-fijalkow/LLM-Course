"""Draw src/figs/moe_layer.svg: an MoE layer with a router, top-2 routing among 8 experts and a shared expert."""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Circle

import style

fg, muted, box, blue, orange, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(11.5, 4.9), facecolor="none")
ax.set_xlim(0, 12)
ax.set_ylim(-0.35, 5.15)
ax.axis("off")


def rbox(x0, y0, w, h, face, edge, lw=1.5, r=0.08):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=face, ec=edge, lw=lw))


def arrow(p, q, color, lw=1.8, rad=0.0, style_="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style_, mutation_scale=14, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls, shrinkA=2, shrinkB=2))


# the token x: a vector of the residual stream
XC, YC = 0.75, 2.45
for k in range(6):
    rbox(XC - 0.16, YC - 0.75 + k * 0.25, 0.32, 0.22, blue, "none", r=0.03)
style.tex(ax, XC, YC + 1.05, r"$x$", ha="center", va="center", fontsize=20)

# router: scores of the 8 experts, the top 2 highlighted
rbox(1.75, 0.05, 1.55, 0.75, box, muted)
style.tex(ax, 2.525, 0.43, r"router $r(x)$", ha="center", va="center", fontsize=15)
arrow((XC, YC - 0.8), (1.75, 0.45), muted, rad=0.25)
scores = [0.35, 0.2, 0.9, 0.3, 0.15, 0.75, 0.4, 0.25]
top = {2, 5}
for e, s in enumerate(scores):
    ax.add_patch(plt.Rectangle((3.55 + e * 0.2, 0.08), 0.15, 0.7 * s, fc=orange if e in top else muted,
                               alpha=1 if e in top else 0.45))
ax.text(4.33, -0.12, "top-2 scores", ha="center", va="center", fontsize=14, color=orange)

# experts: one shared expert, 8 routed experts
EX, EW, EH = 6.0, 1.35, 0.36
ys = [3.75 - e * 0.47 for e in range(8)]
rbox(EX - 0.25, 4.45, EW + 0.5, 0.5, green, "none")
style.tex(ax, EX + EW / 2, 4.7, r"shared expert", ha="center", va="center", fontsize=13, color="#002b36")
for e, y in enumerate(ys):
    sel = e in top
    rbox(EX, y - EH / 2, EW, EH, blue if sel else box, blue if sel else muted, lw=2 if sel else 1)
    style.tex(ax, EX + EW / 2, y, rf"$E_{{{e + 1}}}$", ha="center", va="center", fontsize=16,
              color="#002b36" if sel else muted)
ax.text(EX + EW / 2, ys[-1] - 0.5, "routed experts (MLPs)", ha="center", va="center", fontsize=13, color=muted)

# dispatch: the token goes to the shared expert and to its 2 experts
arrow((XC + 0.2, YC + 0.55), (EX - 0.25, 4.7), green, rad=-0.15)
for e in top:
    arrow((XC + 0.2, YC), (EX, ys[e]), blue, rad=-0.05 if e == 2 else 0.05)
# the selection comes from the router
for e in top:
    arrow((3.6 + e * 0.2 + 0.07, 0.08 + 0.7 * scores[e] + 0.05), (EX - 0.05, ys[e] - 0.1), orange, lw=1.2,
          rad=-0.25, ls=(0, (3, 3)))

# combine: weighted sum
SX, SY = 9.0, 2.45
ax.add_patch(Circle((SX, SY), 0.27, fc=box, ec=fg, lw=1.5))
ax.text(SX, SY, "+", ha="center", va="center", fontsize=22, color=fg)
arrow((EX + EW + 0.25, 4.7), (SX - 0.15, SY + 0.25), green, rad=-0.15)
for e in top:
    arrow((EX + EW, ys[e]), (SX - 0.27, SY), blue, rad=0.08 if e == 2 else -0.08)
style.tex(ax, 7.95, 3.15, r"$g_3(x)$", ha="center", va="center", fontsize=16, color=blue)
style.tex(ax, 7.95, 1.62, r"$g_6(x)$", ha="center", va="center", fontsize=16, color=blue)
arrow((SX + 0.27, SY), (10.25, SY), fg)
style.tex(ax, 10.55, SY, r"$y$", ha="center", va="center", fontsize=20)
style.tex(ax, 10.15, 1.0, r"$y = E_{\mathrm{s}}(x) + \sum_{i \in \mathrm{Top}_2} g_i(x)\, E_i(x)$",
          ha="center", va="center", fontsize=15, color=muted)

style.save(fig, "moe_layer")
