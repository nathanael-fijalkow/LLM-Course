"""Grader of exercise 4. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run


def books():
    return torch.randn(3, 5, 2)                    # m = 3, ksub = 5, d = 6


def check_encode(m):
    cb = books()
    codes = torch.tensor([[0, 1, 2], [4, 3, 0], [2, 2, 2]])
    x = torch.cat([cb[i][codes[:, i]] for i in range(3)], 1) + 0.001
    got = m.pq_encode(x, cb)
    assert got.dtype == torch.uint8, f"codes must be uint8 (one byte), got {got.dtype}"
    assert got.shape == (3, 3) and torch.equal(got.long(), codes), f"got {got.tolist()}, expected {codes.tolist()}"


def check_table(m):
    cb, q = books(), torch.randn(6)
    got = m.adc_table(q, cb)
    want = torch.stack([((cb[i] - q[2 * i:2 * i + 2]) ** 2).sum(1) for i in range(3)])
    assert got.shape == (3, 5) and torch.allclose(got, want), "table[i, j] = ||q_i - centroid_ij||^2"
    codes = torch.randint(5, (7, 3)).to(torch.uint8)
    full = torch.cat([cb[i][codes[:, i].long()] for i in range(3)], 1)
    got = m.adc_distances(got, codes)
    assert got.shape == (7,) and torch.allclose(got, ((full - q) ** 2).sum(1), atol=1e-5), (
        "the sum of the table entries must equal the distance to the decoded vector")


def built(m):
    x, queries = m.make_data()
    index = m.IVFPQ(nlist=32, m=4, ksub=32)
    index.build(x)
    return x, queries, index


def check_build(m):
    x, _, index = built(m)
    ids = torch.cat(list(index.ids))
    assert len(index.ids) == 32 and ids.sort().values.equal(torch.arange(len(x))), "each vector in one cell"
    nearest = torch.cdist(x, index.centroids).argmin(1)
    for c, members in enumerate(index.ids):
        assert (nearest[members] == c).all(), "a vector belongs to the cell of its closest centroid"
    reconstructed = torch.empty_like(x)
    for c, members in enumerate(index.ids):
        assert index.codes[c].shape == (len(members), 4), "codes of a cell: (number of vectors, m)"
        reconstructed[members] = index.centroids[c] + m.pq_decode(index.codes[c], index.codebooks)
    error = ((x - reconstructed) ** 2).sum(1).mean().item()
    plain = m.pq_train(x, 4, 32)
    baseline = ((x - m.pq_decode(m.pq_encode(x, plain), plain)) ** 2).sum(1).mean().item()
    assert error < 0.6 * baseline, (
        f"reconstruction error {error:.2f}, PQ without cells {baseline:.2f}: encode the residuals x - centroid")


def check_search_distances(m):
    x, queries, index = built(m)
    reconstructed = torch.empty_like(x)
    for c, members in enumerate(index.ids):
        reconstructed[members] = index.centroids[c] + m.pq_decode(index.codes[c], index.codebooks)
    for q in queries[:5]:
        ids, distances = index.search(q, 10, nprobe=32)
        want = ((reconstructed - q) ** 2).sum(1)
        assert len(ids) == 10, f"{len(ids)} results, expected 10"
        assert torch.allclose(distances, want[ids], atol=1e-4), (
            "wrong distances: in each cell, the table is computed for the residual of the query, q - centroid")
        assert torch.allclose(distances, want.sort().values[:10], atol=1e-4), "not the closest, or not sorted"
        ids, _ = index.search(q, 10, nprobe=1)
        cell = ((index.centroids - q) ** 2).sum(1).argmin()
        assert set(ids.tolist()) <= set(index.ids[cell].tolist()), "nprobe=1: only the closest cell"


def check_recall(m):
    x, queries, index = built(m)
    truth = torch.cdist(queries, x).topk(10, largest=False).indices

    def average(search):
        return sum(m.recall(search(q), t) for q, t in zip(queries, truth)) / len(queries)

    one = average(lambda q: m.rerank(x, q, index.search(q, 100, 1)[0], 10))
    many = average(lambda q: m.rerank(x, q, index.search(q, 100, 8)[0], 10))
    plain = average(lambda q: index.search(q, 10, 8)[0])
    assert many > 0.9 and many > plain and many >= one, (
        f"recall@10: nprobe 1 {one:.2f}, nprobe 8 {many:.2f}, nprobe 8 without re-ranking {plain:.2f}")


run(__file__, [
    ("PQ encoding", check_encode),
    ("distance tables and lookups", check_table),
    ("building the index on residuals", check_build),
    ("search: residual of the query, nprobe", check_search_distances),
    ("recall with and without re-ranking", check_recall),
])
