"""The odds, exactly as fixed in PREDICTIONS.md."""


def step(visible, inside, hit_rate, factors):
    """visible: chance that a test cloud still shows after two hours. inside: share of predictions in the area.
    factors: list of (name, ratio). Returns the probability that the patch is the test cloud, and the odds."""
    odds = visible * inside / ((1 - visible) * hit_rate)
    for _, r in factors:
        odds *= r
    return odds / (1 + odds), odds


def careful(ratio):
    """Least favourable version of a ratio: halfway to 1 (in the logarithm) if it helps, unchanged if it hurts."""
    return ratio ** 0.5 if ratio > 1 else ratio


def under_both(a, b):
    """Addendum 7: SUPPORTED or CONFIRMED is given only if it holds under both readings of the HIRS rule. a: verdict with the
    corrected rule, b: with the rule as written."""
    rank = {"CONFIRMED": 2, "SUPPORTED": 1}
    return a if a not in rank else {2: "CONFIRMED", 1: "SUPPORTED", 0: "UNDETERMINED"}[min(rank[a], rank.get(b, 0))]


def scale(central, least, tests):
    """tests: dict of test number -> PASS / FAIL / NEUTRAL / UNCLEAR / NO DATA."""
    if central <= 0.10:
        return "REFUTED"
    if central >= 0.99 and least >= 0.90 and all(tests[k] == "PASS" for k in (1, 2, 3)):
        return "CONFIRMED"
    if central >= 0.90 and "FAIL" not in tests.values():
        return "SUPPORTED"
    return "UNDETERMINED"
