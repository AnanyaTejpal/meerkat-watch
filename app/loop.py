"""Retraining loop: how much does the classifier gain from the emails it missed?

A small text classifier starts out knowing three phishing tactics. Every round adds a
new one, counts what got past, then retrains with that round's emails. A second copy
is never retrained, for comparison. Both are scored on the same held-out emails.
"""

import random

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from . import corpus

SEED_FAMILIES = 3


def _fit(pool):
    model = make_pipeline(
        CountVectorizer(ngram_range=(1, 2)),
        LogisticRegression(max_iter=1000),
    )
    texts, labels = zip(*pool)
    return model.fit(texts, labels)


def _flag_rate(model, texts):
    return round(100 * sum(model.predict(texts)) / len(texts))


def run_loop(rounds=5, seed=7):
    rng = random.Random(seed)
    families = corpus.PHISH_FAMILIES
    rounds = max(1, min(rounds, len(families) - SEED_FAMILIES))

    test_rng = random.Random(seed + 99)
    test_phish = [t for t, _ in corpus.gen_phish(families, 4, test_rng, "test")]
    test_ham = [t for t, _ in corpus.gen_ham(4, test_rng, "test")]

    known = families[:SEED_FAMILIES]
    pool = corpus.gen_phish(known, 5, rng, "train") + corpus.gen_ham(5, rng, "train")
    learner = baseline = _fit(pool)

    def row(n, misses):
        return {
            "round": n, "known": len(known), "misses": misses,
            "learner_detection": _flag_rate(learner, test_phish),
            "learner_fp": _flag_rate(learner, test_ham),
            "baseline_detection": _flag_rate(baseline, test_phish),
            "baseline_fp": _flag_rate(baseline, test_ham),
        }

    curve = [row(0, None)]
    for n in range(1, rounds + 1):
        known = families[:SEED_FAMILIES + n]
        phish = corpus.gen_phish(known, 5, rng, "train")
        misses = int(sum(learner.predict([t for t, _ in phish]) == 0))

        pool += phish + corpus.gen_ham(3, rng, "train")
        learner = _fit(pool)
        curve.append(row(n, misses))

    final = curve[-1]
    return {
        "rounds": rounds,
        "seed_families": SEED_FAMILIES,
        "total_families": len(families),
        "curve": curve,
        "summary": {
            "learner_detection": final["learner_detection"],
            "baseline_detection": final["baseline_detection"],
            "learner_fp": final["learner_fp"],
            "lift": final["learner_detection"] - final["baseline_detection"],
        },
    }
