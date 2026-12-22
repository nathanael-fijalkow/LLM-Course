"""Exercise 5: choose what goes into the prompt: diversity and a token budget."""
import torch
import torch.nn.functional as F


def mmr(query, docs, k, lam):
    """Maximal marginal relevance. query: (d,), docs: (n, d). Returns a list of min(k, n) row numbers.

    Pick documents one at a time. At each step take the document not yet picked that maximizes
    lam * cos(query, doc) - (1 - lam) * max over picked docs of cos(doc, picked).
    The maximum is 0 while nothing is picked. Ties: the smallest row number.
    """
    raise NotImplementedError("mmr")


def pack_under_budget(ranking, n_tokens, budget):
    """Go through the ranking; keep a passage if it still fits, skip it otherwise. Returns row numbers."""
    raise NotImplementedError("pack_under_budget")


def fact_coverage(selected, facts, needed):
    """Fraction of the needed facts stated by at least one selected passage. facts[i] is a set."""
    raise NotImplementedError("fact_coverage")


# ---------------------------------------------------------------- data (given)
# The query needs facts A, B and C. Coordinates: (topic A, topic B, topic C, off topic).
QUERY = torch.tensor([1.0, 0.8, 0.6, 0.0])
NEEDED = {"A", "B", "C"}
DOCS = torch.tensor([
    [1.0, 0.3, 0.2, 0.0],     # 0: about A
    [1.0, 0.31, 0.2, 0.0],    # 1: a near copy of 0
    [1.0, 0.3, 0.21, 0.0],    # 2: another near copy
    [0.2, 1.0, 0.0, 0.2],     # 3: about B
    [0.1, 0.0, 1.0, 0.2],     # 4: about C
    [0.0, 0.1, 0.1, 1.0],     # 5: off topic
])
FACTS = [{"A"}, {"A"}, {"A"}, {"B"}, {"C"}, set()]
N_TOKENS = [120, 130, 125, 90, 200, 40]


if __name__ == "__main__":
    for lam in (1.0, 0.8, 0.6, 0.0):
        picked = mmr(QUERY, DOCS, 3, lam)
        print(f"lambda {lam}: {picked}, coverage {fact_coverage(picked, FACTS, NEEDED):.2f}")
