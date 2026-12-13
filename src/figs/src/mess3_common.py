"""The Mess3 hidden Markov model of Shai et al. (2024), shared by belief_mess3.py and belief_mess3_hmm.py.

Three hidden states s_1, s_2, s_3 and three tokens A, B, C. At each step the hidden state stays with
probability 1 - 2x and jumps to each other state with probability x; the new state then emits its own
token with probability alpha and each other token with probability (1 - alpha) / 2. With x = 0.05 and
alpha = 0.85, these are the matrices of the paper.
"""
import numpy as np

X, ALPHA = 0.05, 0.85
FG, BLUE, ORANGE, GREEN, BOX, MUTED = "#eee8d5", "#268bd2", "#cb4b16", "#859900", "#073642", "#93a1a1"
STATE_COLORS = [BLUE, ORANGE, GREEN]
CORNERS = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, np.sqrt(3) / 2]])  # s_1, s_2, s_3 in the plane


def matrices(x=X, alpha=ALPHA):
    """T[k][i, j] = Pr(emit token k and move to s_j | s_i)."""
    b = (1 - alpha) / 2
    P = np.full((3, 3), x) + (1 - 3 * x) * np.eye(3)
    E = np.full((3, 3), b) + (alpha - b) * np.eye(3)
    return np.stack([P * E[:, k] for k in range(3)])


T = matrices()
assert np.allclose(T.sum(0).sum(1), 1)


def update(eta, k):
    """Bayesian update of the belief eta after observing token k."""
    v = eta @ T[k]
    return v / v.sum()


def rgb(eta):
    """Colour of a belief: the mix of the colours of the three states, weighted by the belief."""
    hexes = [tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) for c in STATE_COLORS]
    return np.clip(np.asarray(eta) @ np.array(hexes), 0, 1)


def to_plane(eta):
    return np.asarray(eta) @ CORNERS
