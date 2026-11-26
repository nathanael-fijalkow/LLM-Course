"""Draw src/figs/huginn_recurrence.svg: Huginn's accuracy as a function of the number of loops at test time.

Huginn (Geiping et al., 2025, arXiv 2502.05171) is a 3.5B looped language model trained with a random number of
loops. The same weights are evaluated with r = 4, 8, 16 and 32 loops; zero-shot accuracies from its Table 1.
"""
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue, orange, green = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 15, "text.color": fg, "axes.labelcolor": fg, "xtick.color": fg,
                     "ytick.color": fg, "axes.edgecolor": grid})

r = [4, 8, 16, 32]
results = {"ARC-Easy": ([49.07, 65.11, 69.49, 69.91], blue),
           "HellaSwag": ([43.46, 58.54, 64.67, 65.21], orange),
           "MMLU": ([23.39, 25.29, 31.25, 31.38], green)}
fig, ax = plt.subplots(figsize=(9, 4.2), facecolor="none")
for name, (acc, colour) in results.items():
    ax.plot(r, acc, "o-", color=colour, lw=2.5, ms=7, label=name)
    ax.text(33.5, acc[-1], name, color=colour, va="center", fontsize=14)
ax.set_xscale("log", base=2)
ax.set_xticks(r)
ax.set_xticklabels([str(v) for v in r])
ax.set_xlim(3.4, 52)
ax.set_ylim(15, 75)
ax.set_xlabel("loops $r$ at test time (same weights)")
ax.set_ylabel("zero-shot accuracy (%)")
ax.set_facecolor("none")
ax.grid(alpha=0.2)
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
fig.tight_layout()
style.save(fig, "huginn_recurrence")
