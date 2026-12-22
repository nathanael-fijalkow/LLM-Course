"""Exercise 4: IVF with product quantization of the residuals."""
import torch


def kmeans(x, k, n_iter=15, seed=0):
    """Given. x: (n, d). Returns (k, d) centroids for the squared Euclidean distance."""
    generator = torch.Generator().manual_seed(seed)
    centroids = x[torch.randperm(len(x), generator=generator)[:k]].clone()
    for _ in range(n_iter):
        assign = torch.cdist(x, centroids).argmin(1)
        for j in range(k):
            if (assign == j).any():
                centroids[j] = x[assign == j].mean(0)
    return centroids


def pq_train(x, m, ksub):
    """One k-means of ksub centroids per sub-vector. x: (n, d) -> codebooks (m, ksub, d / m)."""
    return torch.stack([kmeans(part, ksub, seed=i) for i, part in enumerate(x.chunk(m, dim=1))])


def pq_encode(x, codebooks):
    """Replace each sub-vector by the number of its closest centroid. (n, d) -> (n, m), dtype uint8."""
    raise NotImplementedError("pq_encode")


def pq_decode(codes, codebooks):
    """(n, m) codes -> (n, d) reconstructed vectors."""
    return torch.cat([codebooks[i][codes[:, i].long()] for i in range(len(codebooks))], dim=1)


def adc_table(query, codebooks):
    """Squared distances from the sub-vectors of one query (d,) to all centroids: (m, ksub)."""
    raise NotImplementedError("adc_table")


def adc_distances(table, codes):
    """Squared distance from the query to each reconstructed vector, by table lookups only. (n,)."""
    raise NotImplementedError("adc_distances")


class IVFPQ:
    """Coarse k-means cells; in each cell, the PQ codes of the residuals x - centroid of its cell."""

    def __init__(self, nlist, m, ksub):
        self.nlist, self.m, self.ksub = nlist, m, ksub

    def build(self, x):
        """Sets self.centroids (nlist, d), self.codebooks (m, ksub, d/m), and for each cell c
        self.ids[c] (the row numbers of its vectors) and self.codes[c] (their codes)."""
        raise NotImplementedError("IVFPQ.build")

    def search(self, query, k, nprobe):
        """Returns (ids, approximate squared distances) of the k closest vectors in the nprobe closest
        cells, closest first. There may be fewer than k results."""
        raise NotImplementedError("IVFPQ.search")


def rerank(x, query, candidates, k):
    """Sort the candidate ids by their exact distance to the query; return the k closest ids."""
    return candidates[((x[candidates] - query) ** 2).sum(1).argsort()[:k]]


def recall(found, truth):
    """Fraction of the true neighbours that were found."""
    return len(set(found.tolist()) & set(truth.tolist())) / len(truth)


def make_data(n=2000, n_queries=50, d=32, seed=0):
    """Given: clustered vectors, and queries close to some of them."""
    generator = torch.Generator().manual_seed(seed)
    centres = torch.randn(40, d, generator=generator)
    x = centres[torch.randint(40, (n,), generator=generator)] + 0.3 * torch.randn(n, d, generator=generator)
    queries = x[:n_queries] + 0.1 * torch.randn(n_queries, d, generator=generator)
    return x, queries


if __name__ == "__main__":
    x, queries = make_data()
    truth = torch.cdist(queries, x).topk(10, largest=False).indices
    index = IVFPQ(nlist=32, m=4, ksub=32)
    index.build(x)
    print(f"bytes per vector: {4 * x.shape[1]} raw, {index.m} coded")
    for nprobe in (1, 4, 16):
        plain = sum(recall(index.search(q, 10, nprobe)[0], t) for q, t in zip(queries, truth)) / len(queries)
        reranked = sum(recall(rerank(x, q, index.search(q, 100, nprobe)[0], 10), t)
                       for q, t in zip(queries, truth)) / len(queries)
        print(f"nprobe {nprobe:2d}: recall@10 {plain:.2f}, with re-ranking of 100 candidates {reranked:.2f}")
