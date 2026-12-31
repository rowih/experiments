"""Count the results again from the readings beside this file. It needs Python alone.

    python count.py

A comparison is an exact two-sided sign-flip test. It asks how often a difference at least this
large would come up if the two versions were really alike, by swapping them for each word, or
each story, in every possible way.
"""

import json
import os
from collections import Counter, defaultdict
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
FALSE = ("misled", "took it the opposite way", "took it for another event", "took it literally")


def outcome(r: dict) -> str:
    if "chosen" in r:
        if r["chosen"] == r["right"]:
            return "understood"
        if r["chosen"] == r["opposite"]:
            return "took it the opposite way"
        if r["chosen"].startswith("It is a literal report"):
            return "took it literally"
        return "could not tell" if r["chosen"] == "I cannot tell." else "took it for another event"
    if r["believed"] == "cannot tell":
        return "could not tell"
    return "learned the truth" if r["believed"] == r["truth"] else "misled"


def sign_flip(gaps: list) -> float:
    seen = abs(sum(gaps))
    sums = [abs(sum(s * g for s, g in zip(signs, gaps))) for signs in product((1, -1),
                                                                             repeat=len(gaps))]
    return sum(s >= seen for s in sums) / len(sums)


def table(rows: list) -> None:
    by = defaultdict(Counter)
    for r in rows:
        by[r["version"]][outcome(r)] += 1
    for version, n in by.items():
        print("  %-28s %s" % (version, ", ".join("%s %d" % kv for kv in n.most_common())))


def compare(rows: list, one: str, other: str, wanted: tuple) -> None:
    group = "story" if "story" in rows[0] else "word"
    gaps, n = dict.fromkeys(sorted({r[group] for r in rows}), 0), Counter()
    for r in rows:
        if r["version"] in (one, other) and outcome(r) in wanted:
            gaps[r[group]] += 1 if r["version"] == one else -1
            n[r["version"]] += 1
    print("  %s: %d with '%s', %d with '%s', p = %.2g" % (
        "believed something false" if wanted == FALSE else wanted[0],
        n[one], one, n[other], other, sign_flip(list(gaps.values()))))


TESTS = {
    "story-idioms": [("none", "rival", FALSE), ("annals", "rival", FALSE),
                     ("none", "none, marked", FALSE), ("rival", "rival, warned", FALSE)],
    "bare-answers": [("bare", v, FALSE) for v in ("with a reason", "definition", "parting case")],
    "asking-for-facts": [("with a reason", "with what is known", ("learned the truth",))],
    "premise-mark": [("one fact, unmarked", "one fact, marked", FALSE),
                     ("one fact, another clause", "one fact, marked", FALSE),
                     ("two facts, unmarked", "two facts, marked", ("learned the truth",))],
    "earlier": [("bare", "with a reason", FALSE),
                ("with a reason", "with what is known", ("learned the truth",))],
}


def main() -> None:
    for name in ("readings.jsonl", "earlier-readings.jsonl"):
        if not os.path.exists(os.path.join(HERE, name)):
            continue
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            rows = [json.loads(line) for line in f]
        parting = [r for r in rows if r.get("meanings_differ", True)]
        print("%s: %d readings" % (name, len(rows)))
        table(parting)
        if len(parting) < len(rows):
            print("  Where both meanings agree:")
            table([r for r in rows if not r["meanings_differ"]])
        key = "earlier" if name.startswith("earlier") else os.path.basename(HERE)
        for test in TESTS[key]:
            compare(parting, *test)


if __name__ == "__main__":
    main()
