"""Draw src/figs/mi_lens_vs_dla.svg: the final residual stream as a sum of terms, read in two ways.

The logit lens reads a partial sum (the stream x^(l) after l blocks); direct logit attribution reads a single term
(here one attention head), with the scale of the final LayerNorm frozen.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

fg, blue, orange, node, muted, green = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#93a1a1", "#859900"

fig, ax = plt.subplots(figsize=(9.5, 3.4), facecolor="none")
ax.set_facecolor("none"); ax.axis("off")

w, h, gap = 2.05, 0.85, 0.62
terms = [("emb", r"$x^{(0)}$"), ("attn", r"$\mathrm{Attn}^{(0)}$"), ("mlp", r"$\mathrm{MLP}^{(0)}$"),
         ("attn", r"$\mathrm{Attn}^{(1)}$"), ("mlp", r"$\mathrm{MLP}^{(1)}$"), ("dots", ""),
         ("attn", r"$\mathrm{Attn}^{(11)}$"), ("mlp", r"$\mathrm{MLP}^{(11)}$")]
xs, x = [], 0.0
for k, (kind, label) in enumerate(terms):
    if kind == "dots":
        ax.text(x + 0.35, 0, r"$\cdots$", ha="center", va="center", fontsize=22, color=fg)
        xs.append(x + 0.35); x += 0.7 + gap
        continue
    ec = {"emb": muted, "attn": orange, "mlp": green}[kind]
    ax.add_patch(FancyBboxPatch((x, -h / 2), w, h, boxstyle="round,pad=0.04", fc=node, ec=ec, lw=2, zorder=2))
    if kind == "attn":                                   # one thin cell per head
        for j in range(1, 12):
            ax.plot([x + j * w / 12] * 2, [h / 2 - 0.2, h / 2], color=ec, lw=0.8, zorder=3)
    style.tex(ax, x + w / 2, -0.08, label, ha="center", va="center", fontsize=15, color=fg, zorder=4)
    xs.append(x + w / 2)
    x += w
    if k < len(terms) - 1:
        ax.text(x + gap / 2, 0, "+", ha="center", va="center", fontsize=18, color=fg)
        x += gap
style.tex(ax, x + 0.25, 0, r"$=\; x^{(\mathrm{last})}$", ha="left", va="center", fontsize=17, color=fg)
ax.text(xs[1], h / 2 + 0.1, "12 heads", ha="center", va="bottom", fontsize=11, color=orange)

# the logit lens: a partial sum
xl, xr, yb = -0.05, xs[4] + w / 2 + 0.05, -1.05
ax.plot([xl, xl, xr, xr], [yb + 0.2, yb, yb, yb + 0.2], color=blue, lw=2.2)
style.tex(ax, (xl + xr) / 2, yb - 0.2, r"\textbf{logit lens}: a partial sum, $x^{(2)}$, read through $\mathrm{LN}_{\mathrm{last}}$ and $W_U$",
          ha="center", va="top", fontsize=15, color=blue)

# direct logit attribution: one term
hx = xs[6] - w / 2 + 9 * w / 12                          # head 9 of Attn^(11), say
ax.add_patch(Rectangle((hx, h / 2 - 0.2), w / 12, 0.2, fc=orange, ec="none", alpha=0.9, zorder=3))
ax.annotate("", xy=(hx + w / 24, h / 2 + 0.05), xytext=(hx + w / 24, 1.5),
            arrowprops=dict(arrowstyle="<|-", color=orange, lw=2), zorder=1)
for y, line in [(1.15, r"$\mathrm{Logits}_c(\text{Mary}) - \mathrm{Logits}_c(\text{John})$"),
                (1.6, r"through $W_U$, with the scale of $\mathrm{LN}_{\mathrm{last}}$ frozen:"),
                (2.05, r"\textbf{DLA}: one term $x_c$ (a head, an MLP),")]:
    style.tex(ax, hx + w / 24 - 0.15, y, line, ha="right", va="bottom", fontsize=15, color=orange)

ax.set_xlim(-0.4, x + 1.7); ax.set_ylim(-1.9, 2.6)
style.save(fig, "mi_lens_vs_dla")
