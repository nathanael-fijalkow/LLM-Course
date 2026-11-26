"""Draw src/figs/muon_svd.svg: what the singular value decomposition says, and what Muon does with it.

A 2 x 2 matrix M = U Sigma V^T maps the unit circle to an ellipse: the input directions v_1, v_2 (columns of V)
are sent to sigma_1 u_1 and sigma_2 u_2 (columns of U, stretched by the singular values). Muon replaces M by
U V^T, which sends v_i to u_i: the same directions, with every singular value set to 1, so the circle is mapped
to a circle.
"""
import numpy as np
import matplotlib.pyplot as plt
import style  # Agg backend, LaTeX-style math, SVG text as outlines

fg, muted, grid, blue, orange, green = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16", "#859900"


def rot(a):
    return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])


V, U, S = rot(0.35), rot(1.0), np.array([2.2, 0.45])
M = U @ np.diag(S) @ V.T
t = np.linspace(0, 2 * np.pi, 400)
circle = np.stack([np.cos(t), np.sin(t)])

fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), facecolor="none")
panels = [
    (axes[0], circle, [(V[:, 0], r"$v_1$", blue), (V[:, 1], r"$v_2$", orange)], r"input: the unit circle"),
    (axes[1], M @ circle, [(S[0] * U[:, 0], r"$\sigma_1 u_1$", blue), (S[1] * U[:, 1], r"$\sigma_2 u_2$", orange)],
     r"$M = U \Sigma V^\top$: an ellipse"),
    (axes[2], U @ V.T @ circle, [(U[:, 0], r"$u_1$", blue), (U[:, 1], r"$u_2$", orange)],
     r"$U V^\top$: all $\sigma_i$ set to 1"),
]
for ax, curve, arrows, title in panels:
    ax.fill(curve[0], curve[1], color=green, alpha=0.15, lw=0)
    ax.plot(curve[0], curve[1], color=green, lw=2)
    for vec, label, colour in arrows:
        ax.annotate("", xy=vec, xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=colour, lw=2.5, mutation_scale=18))
        off = 0.22 * vec / np.linalg.norm(vec)
        ax.text(vec[0] + off[0], vec[1] + off[1], label, color=colour, fontsize=20, ha="center", va="center")
    ax.axhline(0, color=grid, lw=1)
    ax.axvline(0, color=grid, lw=1)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, color=fg, fontsize=17)
for x0, x1 in ((0.335, 0.365), (0.655, 0.685)):
    fig.text((x0 + x1) / 2, 0.5, r"$\rightarrow$", color=muted, fontsize=30, ha="center", va="center")
print("singular values of M:", np.linalg.svd(M, compute_uv=False).round(3))
style.save(fig, "muon_svd")
