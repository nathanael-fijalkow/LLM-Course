"""Draw src/figs/moe_sparsity.svg: total versus active parameters of open MoE models, with iso-lines of the
active fraction. Numbers from the model cards and configs on the Hugging Face Hub."""
import numpy as np
import matplotlib.pyplot as plt

import style

fg, grid, muted = "#eee8d5", "#586e75", "#93a1a1"
years = {2023: "#93a1a1", 2024: "#268bd2", 2025: "#859900", 2026: "#cb4b16"}
plt.rcParams.update({"font.size": 14, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

# name, year, total (B), active (B), routed experts, experts per token, label offset (points)
models = [
    ("Mixtral 8x7B", 2023, 47, 13, 8, 2, (8, 6)),
    ("DeepSeek-V3", 2024, 671, 37, 256, 8, (-10, 9)),
    ("gpt-oss-120b", 2025, 117, 5.1, 128, 4, (8, -4)),
    ("GLM-4.5", 2025, 355, 32, 160, 8, (-12, 9)),
    ("Kimi K2", 2025, 1000, 32, 384, 8, (8, -14)),
    ("Qwen3.5-397B", 2026, 397, 17, 512, 10, (9, -5)),
    ("DeepSeek-V4-Flash", 2026, 284, 13, 256, 6, (-12, -16)),
    ("DeepSeek-V4-Pro", 2026, 1600, 49, 384, 6, (-8, 10)),
    ("Kimi K3", 2026, 2800, 104, 896, 16, (-10, 8)),
]

fig, ax = plt.subplots(figsize=(10.5, 5.2), facecolor="none")
ax.set_facecolor("none")
ax.set_xscale("log")
ax.set_yscale("log")
xs = np.array([20, 6000])
for frac, label in [(1, "dense: 100%"), (0.3, "30%"), (0.1, "10%"), (0.03, "3%")]:
    ax.plot(xs, frac * xs, color=grid, lw=1, ls="--", zorder=0)
    xl = min(175 / frac, 4200)   # on the top edge, or on the right edge for the lowest line
    ax.text(xl * 1.08, frac * xl, label + " active", color=muted, fontsize=12, ha="left", va="center")
for name, year, total, active, n_exp, k, (dx, dy) in models:
    ax.scatter(total, active, s=30 + 22 * np.log2(n_exp), color=years[year], edgecolor=fg, lw=0.8, zorder=3)
    ax.annotate(f"{name}  ({k}/{n_exp})", (total, active), textcoords="offset points", xytext=(dx, dy),
                ha="left" if dx > 0 else "right", va="center", fontsize=12, color=fg)
ax.set_xlim(20, 6000)
ax.set_ylim(3, 220)
ax.set_xlabel("total parameters (billions)")
ax.set_ylabel("active parameters per token (billions)")
ax.set_xticks([30, 100, 300, 1000, 3000], ["30", "100", "300", "1,000", "3,000"])
ax.set_yticks([3, 10, 30, 100], ["3", "10", "30", "100"])
ax.minorticks_off()
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
for year, c in years.items():
    ax.scatter([], [], color=c, edgecolor=fg, lw=0.8, s=60, label=str(year))
ax.legend(frameon=False, loc="upper left", fontsize=12, labelcolor=fg, title="(experts per token / routed experts)",
          title_fontsize=11, alignment="left")
plt.setp(ax.get_legend().get_title(), color=muted)
fig.tight_layout()
for name, year, total, active, n_exp, k, _ in models:
    print(f"{name:18s} {100 * active / total:5.1f}% active")
style.save(fig, "moe_sparsity")
