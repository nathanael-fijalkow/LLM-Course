"""Draw src/figs/mi_residual_stream.svg: the residual stream of GPT-2 small, with the notation of Part 9.

Block l (numbered 0 to 11) reads the stream x^(l) and writes into it twice: its attention layer gives x^(l+1/2),
its MLP gives x^(l+1). The final stream x^(12) goes down through the final LayerNorm and the unembedding.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

fg, blue, orange, node, muted, green, read = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#93a1a1", "#859900", "#2aa198"

fig, ax = plt.subplots(figsize=(9.5, 3.4), facecolor="none")
ax.set_facecolor("none"); ax.set_aspect("equal"); ax.axis("off")
x0, x1, bh = 1.2, 18.4, 0.3
ax.add_patch(Rectangle((x0, -bh), x1 - x0, 2 * bh, fc=blue, ec="none", alpha=0.35, zorder=0))
style.tex(ax, x0 - 0.15, 0, r"$x^{(0)}$", ha="right", va="center", fontsize=17, color=fg)
ax.text(x0 - 0.15, -0.55, "embedding", ha="right", va="top", fontsize=12, color=muted)


def plus(xc):
    ax.add_patch(Circle((xc, 0), 0.2, fc=node, ec=orange, lw=1.5, zorder=3))
    ax.text(xc, -0.01, "+", ha="center", va="center", fontsize=12, color=fg, zorder=4)


def component(xc, label, ec, w=2.3, h=0.8, y=1.7, fs=15):
    """A box above the stream that reads it (left arrow) and adds its output (right arrow)."""
    ax.add_patch(FancyBboxPatch((xc - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.05", fc=node, ec=ec, lw=2, zorder=2))
    style.tex(ax, xc, y, label, ha="center", va="center", fontsize=fs, color=fg, zorder=3)
    ax.annotate("", xy=(xc - 0.35, y - h / 2 - 0.06), xytext=(xc - 0.35, bh + 0.02),
                arrowprops=dict(arrowstyle="-|>", color=read, lw=2), zorder=1)
    ax.annotate("", xy=(xc + 0.35, 0.2), xytext=(xc + 0.35, y - h / 2 - 0.06),
                arrowprops=dict(arrowstyle="-|>", color=orange, lw=2), zorder=1)
    plus(xc + 0.35)


def stream_label(xc, s):
    style.tex(ax, xc, -0.5, s, ha="center", va="top", fontsize=15, color=fg)


# block 0, compact
component(2.9, r"block $0$", muted, fs=14)
ax.text(2.35, 0.8, "read", ha="right", va="center", fontsize=12, color=read)
ax.text(3.5, 0.8, "add", ha="left", va="center", fontsize=12, color=orange)
ax.text(5.0, 0.9, "…", ha="center", va="center", fontsize=22, color=fg)

# block l, expanded
ax.add_patch(FancyBboxPatch((5.7, 0.6), 5.9, 1.85, boxstyle="round,pad=0.08", fc="none", ec=fg, lw=1, ls="--", alpha=0.5))
style.tex(ax, 8.65, 2.65, r"block $\ell$", ha="center", va="bottom", fontsize=15, color=fg)
component(7.15, r"$\mathrm{Attn}^{(\ell)}$", orange)
component(10.15, r"$\mathrm{MLP}^{(\ell)}$", green)
stream_label(6.1, r"$x^{(\ell)}$")
stream_label(8.65, r"$x^{(\ell+1/2)}$")
stream_label(11.45, r"$x^{(\ell+1)}$")

ax.text(12.6, 0.9, "…", ha="center", va="center", fontsize=22, color=fg)
component(14.3, r"block $11$", muted, fs=14)
stream_label(16.3, r"$x^{(12)}$")

# readout, going down from the final stream to keep the figure compact
xr = 18.1
ax.annotate("", xy=(xr, -1.2), xytext=(xr, -bh), arrowprops=dict(arrowstyle="-|>", color=blue, lw=3, mutation_scale=22))
for yc, label, w in [(-1.6, r"$\mathrm{LN}_{\mathrm{last}}$", 2.4), (-3.0, r"$W_U$", 1.4)]:
    ax.add_patch(FancyBboxPatch((xr - w / 2, yc - 0.36), w, 0.72, boxstyle="round,pad=0.05", fc=node, ec=fg, lw=1.5, zorder=2))
    style.tex(ax, xr, yc, label, ha="center", va="center", fontsize=15, color=fg, zorder=3)
ax.annotate("", xy=(xr, -2.58), xytext=(xr, -2.02), arrowprops=dict(arrowstyle="-|>", color=fg, lw=1.5))
ax.annotate("", xy=(xr, -4.0), xytext=(xr, -3.42), arrowprops=dict(arrowstyle="-|>", color=fg, lw=1.5))
ax.text(xr, -4.1, "logits", ha="center", va="top", fontsize=14, color=fg)
style.tex(ax, 8.65, -1.5, r"residual stream: one vector of $\mathbb{R}^{d}$ per token, $d = 768$",
          ha="center", va="top", fontsize=14, color=blue)

ax.set_xlim(-1.4, 19.8); ax.set_ylim(-4.7, 3.1)
style.save(fig, "mi_residual_stream")
