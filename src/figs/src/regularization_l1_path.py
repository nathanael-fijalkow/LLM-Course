"""Draw src/figs/regularization_l1_path.svg: the lasso path.

The coefficients of a linear regression with 8 features, 4 of them useful, as the L1 penalty grows: they reach
exactly 0 one after the other, the useless ones first (see regularization_common.py).
"""
import numpy as np
import style  # Agg backend, LaTeX-style math, SVG text as outlines
from regularization_common import dataset, lasso_path, draw_path

X, y, beta = dataset()
lams = np.geomspace(1e-3, 4, 60)
W = lasso_path(X, y, lams)
fig, ax = draw_path(lams, W, beta)
k = np.searchsorted(lams, 0.5)
print("lasso at lambda = %.2f:" % lams[k], W[k].round(2))
style.save(fig, "regularization_l1_path")
