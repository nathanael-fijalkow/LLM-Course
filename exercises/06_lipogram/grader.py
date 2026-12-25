"""Grader of exercise 6. Usage: python grader.py [file]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch
import torch.nn.functional as F

from _grading import run

import codecs
import itertools
import math
import unicodedata

# a byte-level vocabulary: pieces of characters, as in real tokenizers
VOCAB = [b"", b"a", b"e", b"t", b" ", "é".encode(), b"\xc3", b"\xa9", b"\xa7", b"th", b"the", b"E"]
EOS = 0
A, E_, T, SPACE, EACUTE, LEAD, ACUTE, CEDILLA = 1, 2, 3, 4, 5, 6, 7, 8


def model(seed, favour_e=True):
    """A random bigram model. With favour_e, the unconstrained model loves the letter e."""
    g = torch.Generator().manual_seed(seed)
    logits = 2 * torch.randn(len(VOCAB) + 1, len(VOCAB), generator=g, dtype=torch.float64)
    if favour_e:
        logits[:, [E_, EACUTE, 10, 11]] += 2
    table = logits.log_softmax(1)
    return lambda tokens: table[tokens[-1] if tokens else len(VOCAB)]


def valid(tokens):
    try:
        text = b"".join(VOCAB[t] for t in tokens).decode()
    except UnicodeDecodeError:
        return False
    return "e" not in unicodedata.normalize("NFD", text).lower()


def exhaustive(logprobs, max_new, min_new):
    scored = []
    for n in range(min_new, max_new + 1):
        for tokens in itertools.product(range(1, len(VOCAB)), repeat=n):
            if valid(tokens):
                score = sum(logprobs(list(tokens[:i]))[t].item() for i, t in enumerate(tokens))
                if n < max_new:
                    score += logprobs(list(tokens))[EOS].item()
                scored.append((score, list(tokens)))
    return max(scored)


def check_has_e(m):
    for text, want in [("a tat", False), ("the", True), ("THE", True), ("café", True), ("Ça va", False),
                       ("Ève", True), ("", False), ("naïf, français", False), ("être", True), ("e\u0301", True)]:
        got = m.has_e(text)
        assert bool(got) == want, f"has_e({text!r}) is {got}, expected {want}"


def check_allowed(m):
    got = list(m.allowed_tokens(VOCAB, b"", EOS))
    assert got == [EOS, A, T, SPACE, LEAD, 9], (
        f"at the start: got {got}, expected {[EOS, A, T, SPACE, LEAD, 9]} (b'\\xc3' starts a character, "
        "a lone continuation byte is not valid UTF-8)")
    got = list(m.allowed_tokens(VOCAB, b"a\xc3", EOS))
    assert got == [CEDILLA], (
        f"after the byte \\xc3: got {got}, expected only {[CEDILLA]}. The next byte completes a character: "
        "\\xa9 would spell é, any other start is invalid, and the text cannot end here")


def check_greedy(m):
    for seed in range(5):
        logprobs = model(seed)
        found = m.beam_search(logprobs, VOCAB, EOS, beam_width=1, max_new_tokens=5)
        assert found is not None, "no result"
        tokens, score = found
        assert valid(tokens), f"the output {tokens} has an e or is not valid UTF-8"
        prefix = []
        for i, t in enumerate(tokens):
            fits = valid if i == 4 else valid_prefix        # the 5th token cannot leave half a character
            allowed = [a for a in range(1, len(VOCAB)) if fits(prefix + [a])]
            assert t in allowed and logprobs(prefix)[t] >= max(logprobs(prefix)[a] for a in allowed) - 1e-9, (
                f"beam_width 1 must follow the most likely allowed token (seed {seed}, got {tokens})")
            prefix.append(t)


def valid_prefix(tokens):
    """True if the bytes of the tokens can start a valid text without e."""
    decoder = codecs.getincrementaldecoder("utf-8")()
    try:
        text = decoder.decode(b"".join(VOCAB[t] for t in tokens))     # keeps an unfinished character aside
    except UnicodeDecodeError:
        return False
    return "e" not in unicodedata.normalize("NFD", text).lower()


def check_exact(m):
    for seed, (max_new, min_new) in enumerate([(4, 1), (4, 1), (4, 3), (3, 1), (4, 2), (4, 4)]):
        logprobs = model(seed)
        score, want = exhaustive(logprobs, max_new, min_new)
        found = m.beam_search(logprobs, VOCAB, EOS, beam_width=10_000, max_new_tokens=max_new,
                              min_new_tokens=min_new)
        assert found is not None, "no result"
        assert abs(found[1] - score) < 1e-8 and list(found[0]) == want, (
            f"with a huge beam the search is exhaustive: got {found[0]} ({found[1]:.3f}), best is {want} "
            f"({score:.3f}), max_new_tokens {max_new}, min_new_tokens {min_new}")


def check_min_length(m):
    def eager(tokens):                              # ending at once is by far the most likely
        p = torch.full((len(VOCAB),), 0.01, dtype=torch.float64)
        p[EOS] = 1 - p[1:].sum()
        return p.log()

    for min_new in (1, 3):
        found = m.beam_search(eager, VOCAB, EOS, 3, 5, min_new_tokens=min_new)
        assert found and len(found[0]) == min_new, (
            f"min_new_tokens={min_new}: got {found}; an empty text has no e, but it is not an answer")


def check_beam_helps(m):
    gains = []
    for seed in range(30):
        logprobs = model(seed, favour_e=False)
        narrow = m.beam_search(logprobs, VOCAB, EOS, 1, 6, min_new_tokens=6)
        wide = m.beam_search(logprobs, VOCAB, EOS, 20, 6, min_new_tokens=6)
        assert narrow and wide, "no result"
        assert valid(wide[0]), f"invalid output {wide[0]}"
        gains.append(wide[1] - narrow[1])
    assert sum(g > 1e-6 for g in gains) >= 5, "a wider beam should often find a better text than greedy"


run(__file__, [
    ("detecting the letter e, with accents", check_has_e),
    ("allowed tokens, including pieces of characters", check_allowed),
    ("beam of width 1 is constrained greedy decoding", check_greedy),
    ("a huge beam finds the best text", check_exact),
    ("minimum length", check_min_length),
    ("wide beam against greedy", check_beam_helps),
])
