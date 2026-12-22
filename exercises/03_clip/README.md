# 3. A tiny CLIP

**Lecture:** Part 6, semantic search, Section 6.4 (contrastive learning, InfoNCE). Images are not covered in the lectures: this exercise shows that the same loss works across two kinds of data.

CLIP ([Radford et al., 2021](https://arxiv.org/abs/2103.00020)) learns an image encoder and a text encoder such that an image and its caption have close embeddings. The data here are 8x8 images with one colored square, and captions such as "a red square at the top left". The encoders and the training loop are given.

In `exercise.py`, write:

- `patchify`: the first step of a vision transformer;
- `clip_loss`: InfoNCE in both directions, with a learned temperature;
- `zero_shot`: classify with one text prompt per class, averaged over several templates;
- `recall_at_k`.

```sh
python grader.py     # the last check trains the model, in a few seconds
```

**Questions.** A batch of 64 pairs has only 12 different classes. What does the loss do with two images of the same class? Remove the position embedding: which classes get confused, and why?
