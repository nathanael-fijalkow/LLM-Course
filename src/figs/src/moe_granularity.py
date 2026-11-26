"""Draw src/figs/moe_granularity.svg: fine-grained experts and a shared expert (DeepSeekMoE, Dai et al., 2024).

Each row has the same total width (the parameters of the layer) and the same highlighted width (the compute
per token); only the way the parameters are cut into experts changes.
"""
from math import comb

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import style

fg, muted, box, blue, green = "#eee8d5", "#93a1a1", "#073642", "#268bd2", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg})

fig, ax = plt.subplots(figsize=(12, 4.6), facecolor="none")
ax.set_xlim(-0.2, 12.4)
ax.set_ylim(-0.3, 6.3)
ax.axis("off")

W, H, X0 = 8.0, 0.7, 0.0   # total width of a row: the parameters of the layer


def row(y, n, chosen, shared=0, title="", count=""):
    gap = 0.06 if n > 8 else 0.12
    w = W / n
    for e in range(n):
        if e < shared:
            face, edge = green, green
        elif e in chosen:
            face, edge = blue, blue
        else:
            face, edge = box, muted
        ax.add_patch(FancyBboxPatch((X0 + e * w + gap / 2, y), w - gap, H, boxstyle="round,pad=0,rounding_size=0.04",
                                    fc=face, ec=edge, lw=1))
    ax.text(X0, y + H + 0.3, title, ha="left", va="center", fontsize=15, color=fg)
    style.tex(ax, W + 0.35, y + H / 2, count, ha="left", va="center", fontsize=16, color=fg)


row(4.7, 8, {2, 5}, title="8 experts, top-2", count=r"$\binom{8}{2} = 28$ combinations")
row(2.45, 32, {1, 6, 9, 14, 19, 22, 27, 30}, title="fine-grained: 32 experts of 1/4 size, top-8",
    count=rf"$\binom{{32}}{{8}} \approx {comb(32, 8) / 1e7:.1f} \times 10^7$")
row(0.2, 32, {4, 9, 13, 18, 21, 26, 30}, shared=1,
    title="fine-grained + shared expert: 1 shared, 31 routed, top-7",
    count=rf"$\binom{{31}}{{7}} \approx {comb(31, 7) / 1e6:.1f} \times 10^6$")
ax.text(W / 2, -0.25, "same parameters (total width), same compute per token (coloured width)",
        ha="center", va="center", fontsize=13, color=muted)
print(comb(8, 2), comb(32, 8), comb(31, 7))
style.save(fig, "moe_granularity")
