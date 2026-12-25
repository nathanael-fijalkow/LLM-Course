"""Grader of exercise 3. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run

import math


def check_patchify(m):
    x = torch.arange(2 * 3 * 4 * 6).reshape(2, 3, 4, 6).float()
    got = m.patchify(x, 2)
    assert got.shape == (2, 6, 12), f"shape {tuple(got.shape)}, expected (2, 6, 12)"
    want = torch.stack([x[:, :, r:r + 2, c:c + 2].flatten(1) for r in (0, 2) for c in (0, 2, 4)], 1)
    assert torch.equal(got, want), "order of the patches (row by row) or inside a patch (channel, row, column)"


def check_loss(m):
    eye = torch.eye(4, dtype=torch.float64)
    scale = torch.tensor(math.log(5.0), dtype=torch.float64)
    got = m.clip_loss(3 * eye, 2 * eye, scale).item()
    want = math.log(math.exp(5) + 3) - 5
    assert abs(got - want) < 1e-8, f"identity pairs: got {got}, expected {want} (normalize, scale by exp)"
    a, b = torch.randn(5, 3, dtype=torch.float64), torch.randn(5, 3, dtype=torch.float64)
    logits = 5 * F.normalize(a, dim=1) @ F.normalize(b, dim=1).T
    rows = -logits.log_softmax(1).diag().mean()
    cols = -logits.log_softmax(0).diag().mean()
    got = m.clip_loss(a, b, scale).item()
    assert abs(got - (rows + cols).item() / 2) < 1e-8, "average the image-to-text and text-to-image losses"


def check_zero_shot(m):
    # class 0: one long prompt and two short ones; normalizing first gives each prompt the same weight
    prompts = torch.tensor([[[10.0, 0.0], [0.0, 1.0], [0.0, 1.0]],
                            [[0.6, 0.8], [0.6, 0.8], [0.6, 0.8]]])
    image = torch.tensor([[0.0, 1.0], [1.0, 0.0]])
    got = m.zero_shot(image, prompts).tolist()
    assert got == [0, 1], f"got {got}, expected [0, 1]: normalize each prompt before averaging, then the average"


def check_recall(m):
    images = torch.tensor([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    texts = torch.tensor([[1.0, 0.1], [1.0, 0.0], [1.0, 1.0]])
    for k, want in [(1, 1 / 3), (3, 1.0)]:
        got = m.recall_at_k(images, texts, k)
        assert abs(got - want) < 1e-6, f"recall@{k}: got {got}, expected {want}"


def check_training(m):
    accuracy, recall = m.evaluate(m.train())
    assert accuracy > 0.9, f"zero-shot accuracy {accuracy:.2f} after training, expected above 0.9"


run(__file__, [
    ("patchify", check_patchify),
    ("symmetric contrastive loss", check_loss),
    ("zero-shot classification with prompt ensembling", check_zero_shot),
    ("recall@k", check_recall),
    ("training: the model classifies images from text prompts (a few seconds)", check_training),
])
