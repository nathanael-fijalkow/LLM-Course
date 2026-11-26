"""Draw src/figs/regularization_l2_path.svg: the ridge path.

The same regression as regularization_l1_path.py with the L2 penalty: all the coefficients shrink smoothly
towards 0 as lambda grows, and none of them reaches it.
"""
import numpy as np
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from regularization_common import dataset, ridge_path, draw_path

X, y, beta = dataset()
lams = np.geomspace(1e-3, 100, 60)
W = ridge_path(X, y, lams)
fig, ax = draw_path(lams, W, beta)
print("ridge at lambda = 1:", W[np.searchsorted(lams, 1.0)].round(2))
style.save(fig, "regularization_l2_path")
