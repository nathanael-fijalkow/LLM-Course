"""Draw src/figs/optim_timeline.svg: the optimizers of the lecture on a timeline, from Cauchy to Muon."""
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, box = "#eee8d5", "#93a1a1", "#073642"
blue, orange, green, red = "#268bd2", "#cb4b16", "#859900", "#dc322f"

# (position on the axis, year, method, who, colour, above?)
events = [
    (0.0, "1847", "gradient descent", "Cauchy", muted, True),
    (0.9, "1951", "SGD", "Robbins, Monro", muted, False),
    (1.8, "1964", "momentum", "Polyak", blue, True),
    (2.7, "1983", "acceleration", "Nesterov", blue, False),
    (4.0, "2011", "AdaGrad", "Duchi et al.", orange, True),
    (4.9, "2012", "RMSProp", "Tieleman, Hinton", orange, False),
    (5.8, "2014", "Adam", "Kingma, Ba", orange, True),
    (6.7, "2017", "AdamW", "Loshchilov, Hutter", orange, False),
    (7.6, "2018", "Shampoo", "Gupta et al.", green, True),
    (8.5, "2024", "Muon", "Jordan et al.", green, False),
    (9.4, "2025", "Muon at scale", "Kimi K2, GLM-4.5", red, True),
    (10.3, "2026", "Muon at 1.6T", "DeepSeek-V4", red, False),
]

fig, ax = plt.subplots(figsize=(13, 3.6), facecolor="none")
ax.set_xlim(-0.7, 11.0)
ax.set_ylim(-1.55, 1.55)
ax.axis("off")
ax.plot([-0.4, 10.7], [0, 0], color=muted, lw=2, solid_capstyle="round")
ax.plot([3.25, 3.35], [-0.1, 0.1], color=muted, lw=2)   # break in the time axis
ax.plot([3.35, 3.45], [-0.1, 0.1], color=muted, lw=2)
for x, year, name, idea, colour, up in events:
    s = 1 if up else -1
    ax.plot([x, x], [0, 0.42 * s], color=colour, lw=2)
    ax.scatter([x], [0], s=70, color=colour, zorder=3, edgecolor=fg, linewidth=1)
    ax.text(x, 0.55 * s, year, color=colour, ha="center", va="bottom" if up else "top", fontsize=13, fontweight="bold")
    ax.text(x, 0.88 * s, name, color=fg, ha="center", va="bottom" if up else "top", fontsize=13)
    ax.text(x, 1.2 * s, idea, color=muted, ha="center", va="bottom" if up else "top", fontsize=11, style="italic")
style.save(fig, "optim_timeline")
