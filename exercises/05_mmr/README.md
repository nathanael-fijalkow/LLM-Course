# 5. Diverse passages under a token budget

**Lecture:** Part 6, semantic search, Section 6.8 (the bag of tricks). A warm-up exercise.

The passages ranked first by a retriever are often near copies of each other. The prompt then repeats one fact and misses the others. **Maximal marginal relevance** ([Carbonell and Goldstein, 1998](https://dl.acm.org/doi/10.1145/290941.291025)) picks passages one by one, trading relevance against similarity to the passages already picked.

In `exercise.py`, write `mmr`, `pack_under_budget` and `fact_coverage`.

```sh
python grader.py
python exercise.py    # the effect of lambda
```

**Question.** What goes wrong when lambda is close to 0?
