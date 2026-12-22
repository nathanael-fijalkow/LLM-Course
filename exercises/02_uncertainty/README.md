# 2. Uncertainty, meaning, and when to answer

**Lecture:** Part 5, post-training, Section 5.6 (binary rewards imply guessing, rewarding calibrated confidence).

A model that does not know often answers anyway. Can we detect it?

1. **Token entropy** measures the uncertainty of one next token. It mixes two things: not knowing the answer, and having many ways to write it.
2. **Semantic entropy** ([Farquhar et al., 2024](https://www.nature.com/articles/s41586-024-07421-0)) samples several answers, groups those with the same meaning (each entails the other), and takes the entropy over the groups. Here a small table of synonyms stands for the entailment model.
3. **Abstention.** If a wrong answer costs `penalty` points and "I don't know" costs nothing, you should answer only when you are confident enough.

In `exercise.py`, write `token_entropy`, `cluster_answers`, `cluster_entropy`, `auroc`, `answer_or_abstain` and `mean_score`. Then run `python exercise.py` to compare strings and meanings on a toy set of sampled answers.

```sh
python grader.py
```

**Questions.** Above which confidence should you answer, as a function of the penalty? A model can give the same false answer every time: what does semantic entropy say then?
