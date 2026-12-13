"""Draw src/figs/attribution_graph_dallas.svg: a schematic attribution graph for two-hop recall.

After Lindsey et al. (2025), "On the Biology of a Large Language Model": on the prompt "Fact: the capital of the
state containing Dallas is", Claude 3.5 Haiku answers "Austin". Groups of latents of the cross-layer transcoder (supernodes) are drawn as
boxes, from the input tokens (bottom) to the output (top); arrows are attributions in the local replacement
model. A simplified redrawing of their figure, not computed here.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, GREEN, BOX = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900", "#073642"

fig, ax = plt.subplots(figsize=(9.5, 5.2), facecolor="none")
ax.set_xlim(-0.2, 10.2); ax.set_ylim(-0.6, 5.1); ax.axis("off")

nodes = {   # name: (x, y, label, colour)
    "tok_capital": (1.6, 0.0, "capital", MUTED),
    "tok_dallas": (5.0, 0.0, "Dallas", MUTED),
    "capital": (1.6, 1.4, "capital", BLUE),
    "texas": (5.0, 1.4, "Texas", BLUE),
    "say_capital": (1.6, 2.4, "say a capital", GREEN),
    "say_austin": (5.0, 3.0, "say Austin", ORANGE),
    "out": (5.0, 4.4, "Austin", FG),
}
W, H = 2.2, 0.62
for name, (x, y, label, col) in nodes.items():
    tok = name.startswith("tok") or name == "out"
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0.04,rounding_size=0.15",
                                facecolor=BOX if not tok else "none", edgecolor=col, lw=2.2))
    ax.text(x, y, label, ha="center", va="center", fontsize=16, color=col if tok else FG,
            fontstyle="italic" if tok else "normal")


def anchor(name, side):
    x, y, *_ = nodes[name]
    return {"top": (x, y + H / 2 + 0.03), "bottom": (x, y - H / 2 - 0.03), "right": (x + W / 2 + 0.03, y),
            "bottom-right": (x + 0.75, y - H / 2 - 0.03), "bottom-left": (x - 0.75, y - H / 2 - 0.03)}[side]


def arrow(a, b, src="top", dst="bottom", col=FG, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(anchor(a, src), anchor(b, dst), arrowstyle="-|>", mutation_scale=18, lw=2,
                                 color=col, ls=ls, connectionstyle=f"arc3,rad={rad}"))


arrow("tok_capital", "capital")
arrow("tok_dallas", "texas")
arrow("capital", "say_capital")
arrow("say_capital", "say_austin", src="right", dst="bottom-left", rad=0.15)
arrow("texas", "say_austin")
arrow("say_austin", "out")
arrow("tok_dallas", "say_austin", src="right", dst="bottom-right", col=MUTED, ls="--", rad=0.35)
ax.text(6.75, 1.4, "shortcut", color=MUTED, fontsize=13, va="center")

ax.text(8.2, 0.0, "input tokens", color=MUTED, fontsize=13, va="center")
ax.text(8.2, 1.4, "supernodes", color=MUTED, fontsize=13, va="center")
ax.text(8.2, 3.0, "output supernodes", color=MUTED, fontsize=13, va="center")
ax.text(8.2, 4.4, "prediction", color=MUTED, fontsize=13, va="center")
ax.text(0.5, -0.6, "Fact: the capital of the state containing Dallas is", color=MUTED, fontsize=13,
        fontstyle="italic", va="center")
style.save(fig, "attribution_graph_dallas")
