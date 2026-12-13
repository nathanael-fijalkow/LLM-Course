"""Draw src/figs/mi_patching_protocol.svg: activation patching on the indirect object prompts.

Each grid is one forward pass: a column per token position, a row per layer (depth upward). The patched run is the
corrupted run in which one activation, the output of block l at position p, is copied from the clean run; only the cells above
and to the right of it can change.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fg, blue, orange, node, muted = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#93a1a1"

fig, ax = plt.subplots(figsize=(9.5, 3.4), facecolor="none")
ax.set_facecolor("none"); ax.set_aspect("equal"); ax.axis("off")

c, rows = 0.62, 5
S2 = 4                                         # column of the repeated name
pl, pp = 1, S2                                 # the patched cell (layer, position)


def grid(x0, title, tokens, fill, patched=False, source=False):
    for i in range(len(tokens)):
        for j in range(rows):
            color, ec, lw, z = fill, node, 1.2, 2
            if (patched or source) and (i, j) == (pp, pl):
                color, ec, lw, z = blue, fg, 2.4, 2.2
            elif patched and i >= pp and j > pl:
                ec, lw, z = blue, 2.0, 2.1         # downstream of the patch: may change
            ax.add_patch(Rectangle((x0 + i * c, j * c), c, c, fc=color, ec=ec, lw=lw, alpha=0.9, zorder=z))
    for i, t in enumerate(tokens):
        color = fg if i != S2 else (blue if fill == blue else orange)
        ax.text(x0 + (i + 0.5) * c, -0.12, t, ha="right", va="top", rotation=55, fontsize=12, color=color,
                weight="bold" if i == S2 else "normal", rotation_mode="anchor")
    ax.text(x0 + len(tokens) * c / 2, rows * c + 1.05, title, ha="center", va="bottom", fontsize=14, color=fg)
    xe = x0 + (len(tokens) - 0.5) * c
    ax.annotate("", xy=(xe, rows * c + 0.55), xytext=(xe, rows * c + 0.04),
                arrowprops=dict(arrowstyle="-|>", color=fg, lw=1.5))
    return xe


clean_t = ["Mary", "and", "John", "went …", "John", "gave …", "to"]
corr_t = ["Mary", "and", "John", "went …", "Mary", "gave …", "to"]
w = len(clean_t) * c
xa, xb, xc = 0.0, w + 2.4, 2 * w + 4.8

e = grid(xa, "clean run", clean_t, blue, source=True)
style.tex(ax, e, rows * c + 0.6, r"Mary, $M > 0$", ha="center", va="bottom", fontsize=14, color=blue)
e = grid(xb, "patched run", corr_t, orange, patched=True)
style.tex(ax, e, rows * c + 0.6, r"$M_{\text{patched}}$", ha="center", va="bottom", fontsize=14, color=fg)
e = grid(xc, "corrupted run", corr_t, orange)
style.tex(ax, e, rows * c + 0.6, r"John, $M < 0$", ha="center", va="bottom", fontsize=14, color=orange)

# copy one activation from the clean run
src = (xa + (pp + 0.5) * c, (pl + 1) * c)
dst = (xb + (pp + 0.5) * c, (pl + 1) * c)
ax.annotate("", xy=dst, xytext=src, arrowprops=dict(arrowstyle="-|>", color=blue, lw=2.2, mutation_scale=18,
                                                    connectionstyle="arc3,rad=-0.3"), zorder=3)
style.tex(ax, (src[0] + dst[0]) / 2, -2.0, r"copy the output of block $\ell$ at position $p$", ha="center", va="top",
          fontsize=13, color=blue)
# every other activation comes from the corrupted input
ax.annotate("", xy=(xb + w + 0.15, rows * c / 2 - 0.5), xytext=(xc - 0.15, rows * c / 2 - 0.5),
            arrowprops=dict(arrowstyle="-|>", color=orange, lw=2.2, mutation_scale=18), zorder=3)
ax.text((xb + w + xc) / 2, rows * c / 2 - 0.35, "input", ha="center", va="bottom", fontsize=12, color=orange)
ax.text(xb + w + 0.12, rows * c - 0.05, "may\nchange", ha="left", va="top", fontsize=11.5, color=blue)

# axes of the first grid
ax.annotate("", xy=(xa - 0.3, rows * c), xytext=(xa - 0.3, 0), arrowprops=dict(arrowstyle="-|>", color=muted, lw=1.2))
ax.text(xa - 0.45, rows * c / 2, "block", rotation=90, ha="right", va="center", fontsize=12, color=muted)

ax.set_xlim(-1.0, xc + w + 0.6); ax.set_ylim(-2.6, rows * c + 1.6)
style.save(fig, "mi_patching_protocol")
