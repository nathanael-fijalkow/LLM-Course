"""Draw src/figs/moe_expert_parallel.svg: expert parallelism on 4 GPUs, with the two all-to-all exchanges of an
MoE layer (dispatch the tokens to the GPUs of their experts, then bring the results back)."""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import style

fg, muted, box = "#eee8d5", "#93a1a1", "#073642"
gpu_colors = ["#268bd2", "#cb4b16", "#859900", "#d33682"]  # one colour per GPU, i.e. per pair of experts
plt.rcParams.update({"font.size": 14, "text.color": fg})

rng = np.random.default_rng(1)
G, T = 4, 6                                   # GPUs, tokens per GPU
dest = rng.integers(0, G, size=(G, T))        # GPU of the expert chosen by each token (top-1, for clarity)

fig, ax = plt.subplots(figsize=(12, 4.6), facecolor="none")
ax.set_xlim(-0.9, 13.0)
ax.set_ylim(-0.6, 4.9)
ax.axis("off")

BW, BH, S = 2.6, 0.8, 0.28                     # GPU box, token square
cols = [0.0, 5.2, 10.4]
ys = [3.3 - g * 1.05 for g in range(G)]


def gpu(x, y, g, label):
    ax.add_patch(FancyBboxPatch((x, y), BW, BH, boxstyle="round,pad=0,rounding_size=0.08", fc=box, ec=muted, lw=1))
    if x == cols[0]:
        ax.text(x - 0.12, y + BH / 2, f"GPU {g}", ha="right", va="center", fontsize=12, color=muted)
    if label:
        style.tex(ax, x + BW - 0.1, y + BH / 2, label, ha="right", va="center", fontsize=12, color=gpu_colors[g])


def token(x, y, c, alpha=1.0):
    ax.add_patch(FancyBboxPatch((x, y), S, S, boxstyle="round,pad=0,rounding_size=0.04", fc=c, ec="none",
                                alpha=alpha))


# before: each GPU holds the tokens of its part of the batch, coloured by the GPU of their expert
for g in range(G):
    gpu(cols[0], ys[g], g, "")
    for t in range(T):
        token(cols[0] + 0.15 + t * 0.37, ys[g] + 0.25, gpu_colors[dest[g, t]])
# after dispatch: each GPU holds the tokens of its two experts, grouped
for g in range(G):
    gpu(cols[1], ys[g], g, rf"$E_{{{2 * g + 1}}}, E_{{{2 * g + 2}}}$")
    mine = [(src, t) for src in range(G) for t in range(T) if dest[src, t] == g]
    for j, _ in enumerate(mine):   # in two rows
        token(cols[1] + 0.12 + (j // 2) * 0.32, ys[g] + 0.08 + (j % 2) * 0.33, gpu_colors[g])
# after combine: the outputs are back where the tokens came from
for g in range(G):
    gpu(cols[2], ys[g], g, "")
    for t in range(T):
        token(cols[2] + 0.15 + t * 0.37, ys[g] + 0.25, gpu_colors[dest[g, t]], alpha=0.55)

# the all-to-all exchanges: every GPU sends to every GPU
for (a, b), name, back in [((cols[0] + BW, cols[1]), "all-to-all\n(dispatch)", False),
                           ((cols[1] + BW, cols[2]), "all-to-all\n(combine)", True)]:
    for g in range(G):
        for h in range(G):   # colour: the GPU of the expert, the receiver of a dispatch or the sender of a combine
            ax.annotate("", xy=(b - 0.05, ys[h] + BH / 2), xytext=(a + 0.05, ys[g] + BH / 2),
                        arrowprops=dict(arrowstyle="-|>", color=gpu_colors[g if back else h], lw=0.9, alpha=0.6, shrinkA=0, shrinkB=0))
    ax.text((a + b) / 2, ys[0] + BH + 0.45, name, ha="center", va="center", fontsize=13, color=fg, linespacing=1.1)
ax.text(cols[0] + BW / 2, ys[0] + BH + 0.4, "tokens of the batch", ha="center", va="center", fontsize=14, color=fg)
ax.text(cols[1] + BW / 2, ys[0] + BH + 0.4, "experts compute", ha="center", va="center", fontsize=14, color=fg)
ax.text(cols[2] + BW / 2, ys[0] + BH + 0.4, "outputs, in place", ha="center", va="center", fontsize=14, color=fg)
ax.text(6.5, ys[-1] - 0.45, "colour of a token: the GPU that holds its expert", ha="center", va="center",
        fontsize=12, color=muted)
style.save(fig, "moe_expert_parallel")
