# 4. IVF-PQ on residuals

**Lecture:** Part 6, semantic search, Section 6.5 (approximate nearest neighbours). The lab calls `IndexIVFPQ` of FAISS; here you write it.

- A k-means splits the vectors into cells (IVF).
- Each vector is stored as the product-quantization code of its **residual**, the vector minus the centroid of its cell.
- At query time, only the `nprobe` closest cells are scanned. In each cell, distances come from a table computed from the residual of the query.
- Optionally, the best candidates are re-ranked with the exact vectors.

`kmeans`, `pq_train`, `pq_decode`, `rerank` and `recall` are given. In `exercise.py`, write `pq_encode`, `adc_table`, `adc_distances`, `IVFPQ.build` and `IVFPQ.search`.

```sh
python grader.py
python exercise.py    # recall as a function of nprobe
```

**Questions.** Why does recall without re-ranking stop improving when `nprobe` grows? Why must the distance table be computed again in each cell?
