"""Draw src/figs/sae_model.svg: the vanilla sparse autoencoder, in the style of toy_superposition_model.svg.

The activation x in R^d is encoded into n > d latents f(x) = ReLU((x - b_dec) W_enc + b_enc), of which only a few
are non-zero (filled), then decoded as x_hat = f(x) W_dec + b_dec: only the active latents contribute (orange
lines). Each column of boxes is a vector, one box per coordinate; here d = 4 and n = 9.
"""
import style  # Agg backend, LaTeX-style math, SVG text as outlines
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fg, blue, orange, node, muted = "#eee8d5", "#268bd2", "#cb4b16", "#073642", "#93a1a1"

fig, ax = plt.subplots(figsize=(10.4, 6.6), facecolor="none")
ax.set_facecolor("none"); ax.axis("off")

S = 0.6                                             # box size, in data units
COLS = {"x": 0.0, "f": 5.0, "o": 10.0}
ACTIVE = {2, 6}                                     # the non-zero latents


def column(x, n, color, filled=()):
    ys = [(n - 1) * S / 2 - k * S for k in range(n)]
    for k, y in enumerate(ys):
        ax.add_patch(FancyBboxPatch((x - S / 2 + 0.05, y - S / 2 + 0.05), S - 0.1, S - 0.1,
                                    boxstyle="round,pad=0.02", fc=color if k in filled else node, ec=color, lw=2))
    return ys


xs = column(COLS["x"], 4, blue)
fs = column(COLS["f"], 9, orange, filled=ACTIVE)
os_ = column(COLS["o"], 4, blue)
for y0 in xs:                                       # the encoder reads every coordinate
    for y1 in fs:
        ax.plot([COLS["x"] + S / 2, COLS["f"] - S / 2], [y0, y1], color=muted, lw=0.6, alpha=0.5, zorder=0)
for k, y0 in enumerate(fs):                         # the decoder: only the active latents contribute
    for y1 in os_:
        if k in ACTIVE:
            ax.plot([COLS["f"] + S / 2, COLS["o"] - S / 2], [y0, y1], color=orange, lw=1.4, alpha=0.9, zorder=0)
        else:
            ax.plot([COLS["f"] + S / 2, COLS["o"] - S / 2], [y0, y1], color=muted, lw=0.4, alpha=0.2, zorder=0)

top = 4.5 * S + 0.45
for key, label in [("x", r"$x \in \mathbb{R}^d$"), ("f", r"$f(x) \in \mathbb{R}^n$"), ("o", r"$\hat x \in \mathbb{R}^d$")]:
    style.tex(ax, COLS[key], top, label, ha="center", va="bottom", fontsize=20, color=fg)
bottom = -4.5 * S - 0.35
for key, label in [("x", "activation"), ("f", "latents, few active"), ("o", "reconstruction")]:
    ax.text(COLS[key], bottom, label, ha="center", va="top", fontsize=15, color=muted)

y1 = bottom - 0.85
style.tex(ax, 6.4, y1, r"$f(x) = \mathrm{ReLU}\big((x - b_{\mathrm{dec}})\,W_{\mathrm{enc}} + b_{\mathrm{enc}}\big)$",
          ha="right", va="center", fontsize=18, color=fg)
style.tex(ax, 6.9, y1, r"$W_{\mathrm{enc}} \in \mathbb{R}^{d \times n}$", ha="left", va="center", fontsize=16, color=muted)
style.tex(ax, 6.4, y1 - 0.8, r"$\hat x = f(x)\,W_{\mathrm{dec}} + b_{\mathrm{dec}}$", ha="right", va="center", fontsize=18,
          color=fg)
style.tex(ax, 6.9, y1 - 0.8, r"$W_{\mathrm{dec}} \in \mathbb{R}^{n \times d}$, row $i$: direction $u_i$", ha="left",
          va="center", fontsize=16, color=muted)
ax.text(5.0, y1 - 1.45, r"here $d = 4$, $n = 9$; the GPT-2 SAE of this section: $d = 768$, $n = 24{,}576$",
        ha="center", va="top", fontsize=15, color=muted)

ax.set_xlim(-1.6, 11.6); ax.set_ylim(y1 - 2.2, top + 0.7); ax.set_aspect("equal")
style.save(fig, "sae_model")
