"""Grader of exercise 5. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run


def brute(query, docs, k, lam):
    picked = []
    for _ in range(min(k, len(docs))):
        scores = []
        for i in range(len(docs)):
            if i in picked:
                continue
            redundancy = max((F.cosine_similarity(docs[i], docs[j], dim=0).item() for j in picked), default=0.0)
            relevance = F.cosine_similarity(query, docs[i], dim=0).item()
            scores.append((lam * relevance - (1 - lam) * redundancy, -i))
        picked.append(-max(scores)[1])
    return picked


def check_relevance(m):
    got = m.mmr(m.QUERY, m.DOCS, 3, 1.0)
    assert list(got) == brute(m.QUERY, m.DOCS, 3, 1.0), f"lambda 1 is ranking by cosine similarity, got {got}"


def check_mmr(m):
    for trial in range(20):
        query, docs = torch.randn(5, dtype=torch.float64), torch.randn(9, 5, dtype=torch.float64) * 3
        lam = [0.0, 0.3, 0.5, 0.8][trial % 4]
        got, want = [int(i) for i in m.mmr(query.float(), docs.float(), 4, lam)], brute(query, docs, 4, lam)
        assert got == want, f"lambda {lam}: got {got}, expected {want}"
    got = m.mmr(torch.ones(3), torch.eye(3), 10, 0.5)
    assert sorted(int(i) for i in got) == [0, 1, 2], f"k larger than the number of documents: got {got}"


def check_budget(m):
    got = m.pack_under_budget([2, 0, 1, 3], [50, 80, 100, 30], 160)
    assert list(got) == [2, 0], f"got {got}, expected [2, 0]"
    got = m.pack_under_budget([1, 2, 0, 3], [50, 80, 100, 30], 140)
    assert list(got) == [1, 0], f"a passage that does not fit is skipped, later ones may fit: got {got}"
    assert list(m.pack_under_budget([0], [10], 5)) == [], "nothing fits"


def check_coverage(m):
    facts = [{"a"}, {"a", "b"}, set(), {"z"}]
    for selected, want in [([0], 1 / 3), ([0, 1, 3], 2 / 3), ([], 0.0)]:
        got = m.fact_coverage(selected, facts, {"a", "b", "c"})
        assert abs(got - want) < 1e-9, f"selected {selected}: got {got}, expected {want}"


def check_effect(m):
    def coverage(lam):
        ranking = m.mmr(m.QUERY, m.DOCS, len(m.DOCS), lam)
        return m.fact_coverage(m.pack_under_budget(ranking, m.N_TOKENS, 450), m.FACTS, m.NEEDED)

    assert coverage(0.6) == 1.0 and coverage(1.0) < 1.0, (
        f"under a budget of 450 tokens: coverage {coverage(0.6):.2f} with MMR, {coverage(1.0):.2f} without")


run(__file__, [
    ("lambda = 1 ranks by relevance", check_relevance),
    ("maximal marginal relevance", check_mmr),
    ("packing under a token budget", check_budget),
    ("fact coverage", check_coverage),
    ("diversity brings the missing facts into the prompt", check_effect),
])
