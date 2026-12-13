"""Draw src/figs/superposition_phase.svg: the phase diagram of a toy model of superposition.

The smallest case of Elhage et al. (2022): n = 2 features stored in m = 1 dimension, x' = ReLU(W^T W x + b).
Feature 1 has importance 1, feature 2 has importance r; both are zero with probability S and uniform on [0, 1]
otherwise. For each (1 - S, r) on a grid we train a few random initializations and keep the best one, then
classify it: only feature 1 represented, only feature 2, or both, in superposition (antipodal: W_1 W_2 < 0).
Runs on CPU in several minutes (24 restarts per point, so that no point is left in a local minimum).
"""
import numpy as np
import torch
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

import style

FG, MUTED, BLUE, ORANGE, GREEN = "#eee8d5", "#93a1a1", "#268bd2", "#cb4b16", "#859900"
plt.rcParams.update({"font.size": 14, "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG,
                     "ytick.color": FG, "axes.edgecolor": MUTED})

torch.manual_seed(0)
N = 28                                            # grid size
density = torch.logspace(-1.5, 0, N)                # 1 - S, the probability that a feature is active
ratio = torch.logspace(-1, 1, N)                  # relative importance of feature 2
K = 24                                            # random initializations per point
D, R = torch.meshgrid(density, ratio, indexing="xy")      # (N ratio rows, N density columns)
D = D.reshape(-1, 1).repeat(1, K).reshape(-1)
R = R.reshape(-1, 1).repeat(1, K).reshape(-1)
imp = torch.stack([torch.ones_like(R), R], 1)     # (instances, 2)
W = torch.nn.Parameter(torch.randn(len(R), 2) * 0.5)
b = torch.nn.Parameter(torch.zeros(len(R), 2))
opt = torch.optim.Adam([W, b], lr=1e-2)
for it in range(3000):
    x = torch.rand(len(R), 512, 2) * (torch.rand(len(R), 512, 2) < D[:, None, None])
    h = (x * W[:, None]).sum(-1, keepdim=True)            # (I, B, 1)
    out = torch.relu(h * W[:, None] + b[:, None])
    loss = (imp[:, None] * (x - out) ** 2).sum(-1).mean(-1)
    opt.zero_grad(); loss.sum().backward(); opt.step()
with torch.no_grad():                             # choose among restarts on a large shared evaluation batch
    eval_loss = torch.zeros(len(R))
    for _ in range(8):
        x = torch.rand(len(R), 4096, 2) * (torch.rand(len(R), 4096, 2) < D[:, None, None])
        out = torch.relu((x * W[:, None]).sum(-1, keepdim=True) * W[:, None] + b[:, None])
        eval_loss += (imp[:, None] * (x - out) ** 2).sum(-1).mean(-1)
Wd = W.detach().reshape(-1, K, 2)[torch.arange(N * N), eval_loss.reshape(-1, K).argmin(1)]
on = Wd.abs() > 0.5
phase = torch.full((N * N,), 3)                   # 3: none of the three phases (should not occur)
phase[on[:, 0] & ~on[:, 1]] = 0
phase[on[:, 1] & ~on[:, 0]] = 1
phase[on[:, 0] & on[:, 1] & (Wd[:, 0] * Wd[:, 1] < 0)] = 2
phase = phase.reshape(N, N).numpy()
print("cells per phase (feature 1 / feature 2 / superposition / other):", np.bincount(phase.ravel(), minlength=4))

fig, ax = plt.subplots(figsize=(7.2, 4.8), facecolor="none")
ax.pcolormesh(density.numpy(), ratio.numpy(), phase, cmap=ListedColormap([BLUE, GREEN, ORANGE, MUTED]), vmin=0, vmax=3,
              shading="nearest", alpha=0.85, rasterized=True)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel(r"feature density $1 - S$ (sparser to the left)")
ax.set_ylabel(r"importance of feature 2 / feature 1")
kw = dict(ha="center", va="center", fontsize=14, color=FG, fontweight="bold")
ax.text(0.33, 0.2, "dedicated dimension\nfor feature 1,\nfeature 2 dropped", **kw)
ax.text(0.33, 4.5, "dedicated dimension\nfor feature 2,\nfeature 1 dropped", **kw)
ax.text(0.07, 1.0, "superposition", **kw)
ax.text(0.07, 0.66, r"$W_1 \approx -W_2$", ha="center", va="center", fontsize=18, color=FG)
ax.set_facecolor("none")
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
fig.tight_layout()
style.save(fig, "superposition_phase")
