"""Draw src/figs/ioi_circuit.svg: the indirect object identification circuit of GPT-2 small (Wang et al., 2022).

Columns are token positions, height is depth; each box is a class of attention heads, placed at the position
where it acts, and the arrows say through which input (query, key or value) a class reads the one below.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fg, blue, orange, node, green, red, muted = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#859900", "#dc322f", "#93a1a1"

fig, ax = plt.subplots(figsize=(13, 6.2), facecolor="none")
ax.set_facecolor("none"); ax.axis("off")

# token positions
cols = {"IO": 1.0, "S1": 3.0, "S1+1": 5.0, "S2": 7.6, "END": 11.0}
words = {"IO": "Mary", "S1": "John", "S1+1": "went", "S2": "John", "END": "to"}
for k, x in cols.items():
    ax.text(x, -0.35, f"{words[k]}", ha="center", va="top", fontsize=14, color=fg)
    ax.text(x, -0.85, k, ha="center", va="top", fontsize=11, color=muted)
    ax.plot([x, x], [0, 6.8], color=muted, lw=0.6, ls=":", alpha=0.6, zorder=0)
ax.text(-0.25, 3.4, "depth", rotation=90, ha="center", va="center", fontsize=12, color=muted)
ax.annotate("", xy=(0.05, 6.7), xytext=(0.05, 0.2), arrowprops=dict(arrowstyle="-|>", color=muted, lw=1.2))

def box(x, y, title, heads, ec, w=2.5, h=0.95, dy=0.0):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.06", fc=node, ec=ec, lw=2, zorder=2))
    ax.text(x, y + 0.17 + dy, title, ha="center", va="center", fontsize=12, color=fg, zorder=3)
    ax.text(x, y - 0.2 - dy, heads, ha="center", va="center", fontsize=10.5, color=ec, zorder=3)
    return x, y, w, h

prev = box(cols["S1+1"], 1.25, "previous token", "2.2  4.11", muted)
dup = box(cols["S2"], 0.75, "duplicate token", "0.1  0.10  3.0", blue)
ind = box(cols["S2"], 2.2, "induction", "5.5  5.8  5.9  6.9", blue)
sinh = box(cols["END"], 3.3, "S-inhibition", "7.3  7.9  8.6  8.10", orange)
nm = box(cols["END"], 5.0, "name movers", "9.6  9.9  10.0", green)
neg = box(8.2, 6.35, "negative name movers", "10.7  11.10", red, w=3.1)
bk = box(14.9, 5.0, "backup name movers", "9.0  9.7  10.1  10.2  10.6\n10.10  11.2  11.9", muted, w=3.4, h=1.3, dy=0.12)

def arrow(p, q, label, color, rad=0.0, lx=0, ly=0):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.8, mutation_scale=16,
                                                    connectionstyle=f"arc3,rad={rad}"), zorder=1)
    if label:
        ax.text((p[0] + q[0]) / 2 + lx, (p[1] + q[1]) / 2 + ly, label, fontsize=11, color=color, ha="center", va="center")

arrow((prev[0] + 0.6, prev[1] + 0.5), (ind[0] - 1.3, ind[1] - 0.25), "K", muted, lx=-0.25, ly=0.15)
arrow((dup[0] + 1.3, dup[1] + 0.2), (sinh[0] - 1.3, sinh[1] - 0.3), "V", blue, lx=0.1, ly=-0.25)
arrow((ind[0] + 1.3, ind[1]), (sinh[0] - 1.3, sinh[1] + 0.1), "V", blue, lx=0, ly=0.22)
arrow((sinh[0], sinh[1] + 0.5), (nm[0], nm[1] - 0.5), "Q", orange, lx=0.25)
ax.annotate("", xy=(nm[0] - 1.3, nm[1]), xytext=(cols["IO"], 0.1), zorder=1,
            arrowprops=dict(arrowstyle="-|>", color=green, lw=1.8, mutation_scale=16, connectionstyle="angle,angleA=90,angleB=180,rad=8"))
ax.text(3.0, nm[1] + 0.22, "V: attend to IO, copy the name", fontsize=11, color=green, ha="center")
arrow((nm[0], nm[1] + 0.5), (nm[0], 7.0), "", green)
style.tex(ax, nm[0], 7.15, r"$\mathrm{Logits}(\text{Mary}) - \mathrm{Logits}(\text{John})$", ha="center", va="bottom", fontsize=14, color=fg)
ax.annotate("", xy=(neg[0] + 1.6, neg[1]), xytext=(nm[0], 6.35),
            arrowprops=dict(arrowstyle="-", color=red, lw=1.2, ls="--"))
ax.text(neg[0], neg[1] - 0.78, "write against the answer", ha="center", fontsize=10.5, color=red)
ax.text(bk[0], bk[1] + 0.95, "take over when the\nname movers are removed", ha="center", fontsize=10.5, color=muted)

ax.set_xlim(-0.6, 16.8); ax.set_ylim(-1.3, 7.8)
style.save(fig, "ioi_circuit")
