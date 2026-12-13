"""Draw src/figs/sae_architecture.svg: the vanilla sparse autoencoder, with its dimensions.

Unlike the bottleneck autoencoders of representation learning, an SAE is overcomplete: the activation
x in R^d (d = 768 for the residual stream of GPT-2 small) is encoded into n >> d latents (n = 24,576 for the SAE
of the lecture), of which only a few are non-zero, and decoded back as the sum of the decoder rows of the active
latents. The strips are vectors (not to scale); the active latents and their decoder rows are in orange.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

import style

FG, MUTED, BLUE, ORANGE, BOX = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#073642"

fig, ax = plt.subplots(figsize=(13, 5.4), facecolor="none")
ax.set_xlim(-1.2, 14.6); ax.set_ylim(-4.1, 3.6); ax.axis("off")


def strip(x0, n_cells, height, colours, width=0.55):
    """A vertical vector of n_cells cells centred at y = 0; colours[i] is the colour of cell i."""
    h = height / n_cells
    for i in range(n_cells):
        ax.add_patch(Rectangle((x0, height / 2 - (i + 1) * h), width, h, facecolor=colours[i], edgecolor=MUTED,
                               lw=0.6))
    return [height / 2 - (i + 0.5) * h for i in range(n_cells)]


# the input and the reconstruction: d cells (drawn as 8), dense
dense = [BLUE] * 8
strip(0, 8, 2.4, dense)
strip(13.2, 8, 2.4, dense)

# the latents: n cells (drawn as 32), sparse
active = {5: ORANGE, 17: ORANGE, 26: ORANGE}
ys = strip(6.3, 32, 6.4, [active.get(i, BOX) for i in range(32)])

# encoder and decoder as trapezoids: the hidden layer is wider than the input, not narrower
ax.add_patch(Polygon([(1.0, 1.2), (5.9, 3.2), (5.9, -3.2), (1.0, -1.2)], closed=True, facecolor=BOX,
                     edgecolor=MUTED, lw=1.5))
ax.add_patch(Polygon([(7.25, 3.2), (12.75, 1.2), (12.75, -1.2), (7.25, -3.2)], closed=True, facecolor=BOX,
                     edgecolor=MUTED, lw=1.5))
style.tex(ax, 3.45, 0.35, r"$W_{\text{enc}} \in \mathbb{R}^{d \times n}$", fontsize=21, color=FG, ha="center",
          va="center")
style.tex(ax, 3.45, -0.55, r"$+\,b_{\text{enc}}$, ReLU", fontsize=19, color=FG, ha="center", va="center")
style.tex(ax, 9.55, 2.2, r"$W_{\text{dec}} \in \mathbb{R}^{n \times d}$", fontsize=21, color=FG, ha="center",
          va="center")

# inside the decoder: the rows of the active latents, scaled by their activations and summed
for k, i in enumerate(active):
    y = 0.85 - 0.85 * k
    ax.add_patch(Rectangle((8.4, y - 0.17), 3.2, 0.34, facecolor=ORANGE, edgecolor="none"))
    ax.add_patch(FancyArrowPatch((6.9, ys[i]), (8.35, y), arrowstyle="-|>", mutation_scale=14, lw=1.6,
                                 color=ORANGE, connectionstyle="arc3,rad=0.0"))
style.tex(ax, 10.0, -1.75, r"$\hat x = \sum_i f_i(x)\, W_{\text{dec},i} + b_{\text{dec}}$", fontsize=20,
          color=FG, ha="center", va="center")
ax.add_patch(FancyArrowPatch((11.7, 0.0), (13.1, 0.0), arrowstyle="-|>", mutation_scale=16, lw=1.8, color=FG))

# labels under the vectors
style.tex(ax, 0.27, -1.75, r"$x \in \mathbb{R}^d$", fontsize=21, color=FG, ha="center", va="top")
style.tex(ax, 0.27, -2.45, r"$d = 768$", fontsize=18, color=MUTED, ha="center", va="top")
style.tex(ax, 13.47, -1.75, r"$\hat x \in \mathbb{R}^d$", fontsize=21, color=FG, ha="center", va="top")
style.tex(ax, 6.57, -3.45, r"$f(x) \in \mathbb{R}^n$: $n = 24{,}576$ latents, about $70$ active",
          fontsize=19, color=FG, ha="center", va="top")
ax.text(0.27, 1.6, "activation", color=MUTED, fontsize=16, ha="center")
ax.text(13.47, 1.6, "reconstruction", color=MUTED, fontsize=16, ha="center")
ax.text(10.0, 1.3, "row $i$: direction of latent $i$", color=ORANGE, fontsize=15, ha="center")

style.save(fig, "sae_architecture")
