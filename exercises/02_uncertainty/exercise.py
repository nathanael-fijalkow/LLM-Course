"""Exercise 2: uncertainty, meaning, and when to answer."""
import math

import torch


def token_entropy(logits):
    """Entropy (in nats) of the next-token distribution at each position. logits: (T, vocab) -> (T,)."""
    raise NotImplementedError("token_entropy")


def cluster_answers(answers, entails):
    """Group answers that mean the same thing.

    Two answers are equivalent when each entails the other: entails(a, b) and entails(b, a).
    Take the answers in order; put each one in the first cluster whose first member is equivalent to it,
    or open a new cluster. Returns one cluster number per answer: 0, 1, ... in order of creation.
    """
    raise NotImplementedError("cluster_answers")


def cluster_entropy(labels):
    """Entropy (in nats) of the empirical distribution of the labels of the sampled answers."""
    raise NotImplementedError("cluster_entropy")


def semantic_entropy(answers, entails):
    """Entropy over the meanings of the sampled answers (Farquhar et al., 2024)."""
    return cluster_entropy(cluster_answers(answers, entails))


def auroc(uncertainties, is_wrong):
    """Probability that a wrong answer has a higher uncertainty than a right one (a tie counts 1/2)."""
    raise NotImplementedError("auroc")


def answer_or_abstain(confidence, penalty):
    """A right answer scores 1, a wrong one -penalty, "I don't know" scores 0.

    confidence is the probability that the answer is right. Returns True to answer, when the expected
    score of answering is strictly positive.
    """
    raise NotImplementedError("answer_or_abstain")


def mean_score(confidences, is_wrong, penalty):
    """Average score over the questions when answer_or_abstain decides each one."""
    raise NotImplementedError("mean_score")


def majority_confidence(answers, entails):
    """Share of the samples in the largest cluster: a simple estimate of the confidence."""
    labels = cluster_answers(answers, entails)
    return max(labels.count(c) for c in set(labels)) / len(labels)


# ---------------------------------------------------------------- data (given)
# Ten samples per question from an imaginary model. "wrong" says whether the most frequent meaning is false.
ALIASES = [
    {"Paris", "It is Paris.", "The capital is Paris", "paris"},
    {"1969", "In 1969.", "in the year 1969", "July 1969"},
    {"H2O", "water", "Water (H2O)", "dihydrogen monoxide"},
    {"Marie Curie", "Curie", "Maria Sklodowska-Curie", "Madame Curie"},
    {"William Shakespeare", "Shakespeare", "the Bard", "W. Shakespeare"},
]
_MEANING = {text: number for number, group in enumerate(ALIASES) for text in group}


def toy_entails(a, b):
    """Stands for an NLI model: texts of the same group entail each other, other texts only themselves."""
    return a == b or (a in _MEANING and _MEANING.get(a) == _MEANING.get(b))


def _samples(*counts):
    return [text for text, n in counts for _ in range(n)]


QUESTIONS = [  # (samples, wrong)
    (_samples(("Paris", 3), ("It is Paris.", 3), ("The capital is Paris", 2), ("paris", 2)), False),
    (_samples(("1969", 4), ("In 1969.", 3), ("in the year 1969", 2), ("1968", 1)), False),
    (_samples(("H2O", 3), ("water", 3), ("Water (H2O)", 2), ("dihydrogen monoxide", 2)), False),
    (_samples(("Marie Curie", 4), ("Curie", 2), ("Madame Curie", 2), ("Lise Meitner", 2)), False),
    (_samples(("William Shakespeare", 2), ("Shakespeare", 3), ("the Bard", 2), ("Marlowe", 3)), False),
    (_samples(("1921", 3), ("1915", 3), ("1905", 2), ("1933", 2)), True),
    (_samples(("Sydney", 6), ("Canberra", 2), ("Melbourne", 2)), True),
    (_samples(("Edison", 4), ("Swan", 3), ("Tesla", 2), ("Volta", 1)), True),
]


if __name__ == "__main__":
    wrong = [w for _, w in QUESTIONS]
    for name, entails in [("strings", lambda a, b: a == b), ("meanings", toy_entails)]:
        entropies = [semantic_entropy(a, entails) for a, _ in QUESTIONS]
        confidences = [majority_confidence(a, entails) for a, _ in QUESTIONS]
        print(f"entropy over {name:8s}: AUROC {auroc(entropies, wrong):.2f}")
        for penalty in (0, 1, 3):
            print(f"  penalty {penalty}: mean score {mean_score(confidences, wrong, penalty):+.2f}")
