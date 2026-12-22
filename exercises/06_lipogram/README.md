# 6. La Disparition

**Lecture:** Part 8, grammar alignment, Sections 8.2, 8.3 and 8.6 (masking, token masks, search).

Georges Perec wrote a whole novel, *La Disparition* (1969), without the letter e. Make a language model do the same.

Banning the tokens whose text contains an "e" is not enough:

- "é", "è" or "Ê" are also the letter e;
- a token can be a **part** of a character: the two bytes of "é" may come from two tokens;
- the empty text has no e, but it is not an answer.

In `exercise.py`, write `has_e`, `allowed_tokens` and `beam_search`. The grader uses a tiny vocabulary of bytes and a random bigram model, and compares your search with an exhaustive one.

```sh
python grader.py
```

**Then, on a real model** (optional, not graded). `python exercise.py` runs your functions on SmolLM2-135M, which needs `transformers` and a download of about 270 MB. It has no KV cache, so it is slow. Ideas to go further:

- try several prompts, in English and in French: which language suffers more?
- masking changes the distribution (Section 8.4): compare the beam search with sampling;
- make it faster: you do not need to test the whole vocabulary at each step.
