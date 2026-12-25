"""Grader of exercise 2. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run

import math


def close(a, b, what):
    assert abs(a - b) < 1e-6, f"{what}: got {a}, expected {b}"


def check_token_entropy(m):
    logits = torch.tensor([[0.0, 0.0, 0.0, 0.0], [100.0, 0.0, 0.0, 0.0], [math.log(3), 0.0, -1e9, -1e9]])
    got = m.token_entropy(logits)
    want = torch.tensor([math.log(4), 0.0, -(0.75 * math.log(0.75) + 0.25 * math.log(0.25))])
    assert got.shape == (3,), f"shape {tuple(got.shape)}, expected (3,)"
    assert torch.allclose(got, want, atol=1e-5), f"got {got.tolist()}, expected {want.tolist()} (in nats)"


def check_clusters(m):
    # "a dog" entails "an animal" but not the other way round: different meanings
    pairs = {("a dog", "an animal"), ("a hound", "a dog"), ("a dog", "a hound")}
    entails = lambda a, b: a == b or (a, b) in pairs
    got = m.cluster_answers(["an animal", "a dog", "a hound", "an animal", "a cat"], entails)
    assert got == [0, 1, 1, 0, 2], f"got {got}, expected [0, 1, 1, 0, 2] (entailment must hold both ways)"
    got = m.cluster_answers(["a dog", "an animal"], entails)        # the specific answer comes first
    assert got == [0, 1], f"got {got}, expected [0, 1] (entailment must hold both ways)"


def check_entropy(m):
    close(m.cluster_entropy([0, 0, 0, 0]), 0.0, "one cluster")
    close(m.cluster_entropy([0, 1, 0, 1]), math.log(2), "two equal clusters")
    close(m.semantic_entropy(["a", "A", "a", "b"], lambda x, y: x.lower() == y.lower()),
          -(0.75 * math.log(0.75) + 0.25 * math.log(0.25)), "semantic entropy of a, A, a, b ignoring case")


def check_auroc(m):
    close(m.auroc([0.9, 0.8, 0.1, 0.2], [True, True, False, False]), 1.0, "perfect separation")
    close(m.auroc([0.1, 0.2, 0.9, 0.8], [True, True, False, False]), 0.0, "reversed")
    close(m.auroc([0.5, 0.5, 0.5], [True, False, False]), 0.5, "all tied")
    close(m.auroc([0.3, 0.7, 0.5, 0.7], [False, True, True, False]), 0.625, "with one tie")


def check_decision(m):
    for confidence, penalty, want in [(0.6, 0, True), (0.01, 0, True), (0.6, 1, True), (0.5, 1, False),
                                      (0.7, 3, False), (0.8, 3, True), (0.89, 9, False), (0.91, 9, True)]:
        got = m.answer_or_abstain(confidence, penalty)
        assert bool(got) == want, f"confidence {confidence}, penalty {penalty}: got {got}, expected {want}"


def check_score(m):
    confidences, wrong = [0.9, 0.6, 0.8, 0.3], [False, True, False, True]
    close(m.mean_score(confidences, wrong, 0), 0.5, "penalty 0: answer everything")
    close(m.mean_score(confidences, wrong, 1), 0.25, "penalty 1")
    close(m.mean_score(confidences, wrong, 3), 0.5, "penalty 3")


def check_experiment(m):
    wrong = [w for _, w in m.QUESTIONS]
    strings = m.auroc([m.semantic_entropy(a, lambda x, y: x == y) for a, _ in m.QUESTIONS], wrong)
    meanings = m.auroc([m.semantic_entropy(a, m.toy_entails) for a, _ in m.QUESTIONS], wrong)
    assert meanings > 0.8 > strings, f"AUROC over meanings {meanings:.2f}, over strings {strings:.2f}"


run(__file__, [
    ("entropy of the next-token distribution", check_token_entropy),
    ("clustering by two-way entailment", check_clusters),
    ("entropy over clusters", check_entropy),
    ("AUROC", check_auroc),
    ("answer or abstain", check_decision),
    ("mean score", check_score),
    ("meanings detect wrong answers better than strings", check_experiment),
])
