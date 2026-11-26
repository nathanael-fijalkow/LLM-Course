"""Shared simulation of adamw_l2_in_adam.py and adamw_decoupled.py: L2 regularization inside Adam versus
decoupled weight decay (AdamW).

Two weights start at 1. Their gradients are pure noise, of standard deviation 0.001 for the first and 10 for
the second, so that only the regularization should move them on average. With L2 inside Adam, the decay term
is divided by Adam's estimate of the gradient scale: the weight with small gradients is pulled to 0 at full
speed, the other one barely moves. AdamW shrinks both at the rate eta * lambda per step, whatever their gradients.
"""
import numpy as np
import matplotlib.pyplot as plt

FG, MUTED, GRID, BLUE, ORANGE = "#eee8d5", "#93a1a1", "#586e75", "#268bd2", "#cb4b16"
plt.rcParams.update({"font.size": 14, "text.color": FG, "axes.labelcolor": FG, "xtick.color": FG,
                     "ytick.color": FG, "axes.edgecolor": GRID})

LR, LAM, B1, B2, EPS, T = 1e-3, 0.1, 0.9, 0.999, 1e-8, 20000
SCALES = np.array([1e-3, 10.0])


def run(decoupled, seed=0):
    rng = np.random.default_rng(seed)
    w, m, v = np.ones(2), np.zeros(2), np.zeros(2)
    out = [w.copy()]
    for t in range(1, T + 1):
        g = SCALES * rng.standard_normal(2)
        if not decoupled:
            g = g + LAM * w                                          # L2: the decay goes through Adam
        m = B1 * m + (1 - B1) * g
        v = B2 * v + (1 - B2) * g ** 2
        w = w - LR * (m / (1 - B1 ** t)) / (np.sqrt(v / (1 - B2 ** t)) + EPS)
        if decoupled:
            w = w - LR * LAM * w                                     # AdamW: the decay acts on the weight
        out.append(w.copy())
    return np.array(out)


def draw(decoupled):
    w = run(decoupled)
    steps = np.arange(T + 1)
    fig, ax = plt.subplots(figsize=(11, 3.8), facecolor="none")
    ax.plot(steps, w[:, 0], color=BLUE, lw=2.5, label=r"weight with small gradients (std $10^{-3}$)")
    ax.plot(steps, w[:, 1], color=ORANGE, lw=2.5, label="weight with large gradients (std 10)")
    ax.set_xlabel("step")
    ax.set_ylabel("weight")
    ax.set_ylim(-0.05, 1.15)
    ax.set_facecolor("none")
    ax.grid(alpha=0.2)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    print("decoupled" if decoupled else "L2 in Adam", "| weights after", T, "steps:", w[-1].round(3),
          "| step where the first weight is below 0.05:", int(np.argmax(np.abs(w[:, 0]) < 0.05)))
    return fig, ax
