# Exercises

Short programming exercises that go with the lectures. They complement the labs of the notebooks. All run on a laptop CPU, need only PyTorch, and need no API key.

| Exercise | What you write | Lecture |
|----------|----------------|---------|
| [1. KV cache](01_kv_cache/) | Grouped-query attention with a KV cache and a sliding window | Part 2, advanced architectures |
| [2. Uncertainty](02_uncertainty/) | Token entropy, semantic entropy, when to answer "I don't know" | Part 5, post-training |
| [3. Tiny CLIP](03_clip/) | Patches, the symmetric contrastive loss, zero-shot classification | Part 6, semantic search |
| [4. IVF-PQ](04_ivfpq/) | An inverted file index with product quantization of residuals | Part 6, semantic search |
| [5. MMR](05_mmr/) | Choosing diverse passages under a token budget | Part 6, semantic search |
| [6. La Disparition](06_lipogram/) | Constrained beam search: write without the letter e | Part 8, grammar alignment |

## How to work

Each folder has four files:

- `README.md`: the problem;
- `exercise.py`: fill in the functions that raise `NotImplementedError`;
- `grader.py`: run it to check your work;
- `solution.py`: one solution. Solutions are released later.

From the folder of an exercise:

```sh
python grader.py               # checks exercise.py
python grader.py my_file.py    # checks another file
```

The graders are deterministic and work offline. `_grading.py` is the small runner that they share.
