"""How large an effect the test of the wording can find (PLAN.md § 6), by simulation. It
calls no model.

    python experiments/quoted-words/power.py

Each of the 12 messages has a rate of misreading of its own, drawn from a beta
distribution about the mean, so that some messages mislead more than others, and the new
wording lowers every message's rate in the same proportion. The rule that stops the run
and the test of significance are those of PLAN.md §§ 5 and 6.
"""
import random
from functools import lru_cache
from math import comb

ITEMS = 12
CONCENTRATION = 3.0     # of the beta distribution: a low value, so that messages differ much
RUNS = 10000
SEED = 20261222
FIRST, FLOOR = 2, 3     # the first two samples, and the misreadings the old wording needs
LEVEL = 0.05


@lru_cache(None)
def split(n_old: int, n_new: int, total: int) -> dict:
    """How `total` misreadings of one message fall to the new wording by chance."""
    ways = comb(n_old + n_new, total)
    return {k: comb(n_new, k) * comb(n_old, total - k) / ways
            for k in range(max(0, total - n_old), min(n_new, total) + 1)}


@lru_cache(None)
def by_chance(cells: tuple) -> dict:
    """The distribution of the new wording's misreadings over all the messages."""
    out = {0: 1.0}
    for cell in cells:
        following = {}
        for a, p in out.items():
            for b, q in split(*cell).items():
                following[a + b] = following.get(a + b, 0.0) + p * q
        out = following
    return out


def p_value(cells: list, new: int) -> float:
    """The exact two-sided permutation test within messages: `cells` holds, for each, its
    trials under the old wording, its trials under the new and its misreadings in all."""
    chance = by_chance(tuple(sorted(cells)))
    return min(1.0, sum(p for p in chance.values() if p <= chance[new] * (1 + 1e-9)))


def simulate(samples: int, old_rate: float, new_rate: float) -> tuple:
    """The share of runs that find the new wording better, and the share stopped."""
    rng = random.Random("%d %d %s %s" % (SEED, samples, old_rate, new_rate))
    found = stopped = 0
    for _ in range(RUNS):
        cells, new, old, early = [], 0, 0, 0
        for _ in range(ITEMS):
            rate = rng.betavariate(old_rate * CONCENTRATION, (1 - old_rate) * CONCENTRATION)
            a = [rng.random() < rate for _ in range(samples)]
            b = sum(rng.random() < rate * new_rate / old_rate for _ in range(samples))
            early += sum(a[:FIRST])
            old, new = old + sum(a), new + b
            cells.append((samples, samples, sum(a) + b))
        if early < FLOOR:
            stopped += 1
        elif new < old and p_value(cells, new) < LEVEL:
            found += 1
    return found / RUNS, stopped / RUNS


def main() -> None:
    sizes = (4, 8)
    print("misread under old, new | " + " | ".join(
        "%d trials: found, stopped" % (2 * ITEMS * n) for n in sizes))
    for old, new in ((.33, .33), (.33, .03), (.33, .10), (.33, .165), (.20, .02), (.20, .10)):
        print("%.3g%%, %.3g%% | " % (100 * old, 100 * new) + " | ".join(
            "%.0f%%, %.0f%%" % tuple(100 * x for x in simulate(n, old, new)) for n in sizes))


if __name__ == "__main__":
    main()
