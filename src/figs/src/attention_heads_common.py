"""Shared drawing for the figures of the head types of the indirect object circuit (Section 9.5).

A sentence is drawn as a row of token boxes. A head acting at one position (the query, orange border)
attends to another position (the key, blue border): an arc goes from the query to the key. The text under
the row says what the head writes into the residual stream at the query position.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

FG, MUTED, BLUE, ORANGE, GREEN, NODE = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900", "#073642"
W, GAP, H = 1.35, 0.18, 0.75               # box width, gap between boxes, box height


def draw(tokens, query, keys, writes, faint=(), output=None):
    """tokens: words; query: index of the acting position; keys: indices it attends to;
    writes: the text written at the query; faint: extra (query, key) arcs drawn lightly;
    output: a token shown as the prediction after the last box."""
    n = len(tokens)
    fig, ax = plt.subplots(figsize=(1.4 * n + 1.2, 3.4), facecolor="none")
    ax.set_facecolor("none"); ax.axis("off")
    xs = [k * (W + GAP) for k in range(n)]
    for k, (x, t) in enumerate(zip(xs, tokens)):
        ec = ORANGE if k == query else BLUE if k in keys else MUTED
        lw = 3 if (k == query or k in keys) else 1.2
        ax.add_patch(FancyBboxPatch((x - W / 2, -H / 2), W, H, boxstyle="round,pad=0.03", fc=NODE, ec=ec, lw=lw))
        ax.text(x, 0, t, ha="center", va="center", fontsize=15, color=FG)

    RAD = 0.35
    def arc(q, k, color, lw, alpha=1.0):
        # going right to left (q > k), a positive rad bends the arc upward
        ax.add_patch(FancyArrowPatch((xs[q], H / 2 + 0.05), (xs[k], H / 2 + 0.05),
                                     connectionstyle=f"arc3,rad={RAD if q > k else -RAD}",
                                     arrowstyle="-|>", mutation_scale=18, color=color, lw=lw, alpha=alpha))

    for q, k in faint:
        arc(q, k, MUTED, 1.2, 0.6)
    for k in keys:
        arc(query, k, ORANGE, 2.5)
    ha, x0 = ("right", xs[query] + W / 2) if query > n / 2 else ("left", xs[query] - W / 2)
    ax.text(x0, -H / 2 - 0.35, writes, ha=ha, va="top", fontsize=15, color=ORANGE)
    if output is not None:
        x = xs[-1] + W / 2 + 0.25
        ax.annotate("", xy=(x + 0.9, 0), xytext=(x, 0), arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=2.5))
        ax.text(x + 1.05, 0, output, ha="left", va="center", fontsize=16, color=GREEN, weight="bold")
    right = xs[-1] + W / 2 + (2.6 if output is not None else 0.3)
    ax.set_xlim(xs[0] - W / 2 - 0.3, right)
    span = max([abs(query - k) for k in keys] + [abs(q - k) for q, k in faint] + [1]) * (W + GAP)
    ax.set_ylim(-1.5, H / 2 + RAD * span / 2 + 0.5)
    ax.set_aspect("equal")
    return fig, ax
