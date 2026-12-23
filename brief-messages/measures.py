"""The measures, how they are read, and the rules that stop the run, fixed before it.

    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/measures.py

It calls no model, and writes `transcripts/results.json`.
"""

import gzip
import json
import math
import os
import random
from collections import Counter
from itertools import combinations

from wording import CONFIG, FACTS, HERE, STATES, state_text

from rowih.notation import sexp

TRANSCRIPTS = os.path.join(HERE, "transcripts")
COLD, LOG = "cold", "with the exchange"
DECLINED = "model refusal"
FIELDS = ("force", "basis", "strength", "polarity")


def load(path: str) -> list:
    """The records of a file, or of its packed copy."""
    if not os.path.exists(path):
        if not os.path.exists(path + ".gz"):
            return []
        with gzip.open(path + ".gz", "rt", encoding="utf-8") as f:
            return [json.loads(line) for line in f]
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def names(config: dict) -> list:
    return ["%s-%d" % (c, i + 1) for c, n in config["pairs"].items() for i in range(n)] + [
        "alone"]


def of(rounds: dict, condition: str) -> dict:
    return {n: r for n, r in rounds.items() if n.split("-")[0] == condition}


def share(values) -> float | None:
    values = list(values)
    return sum(values) / len(values) if values else None


# The rules that stop the run.

def pilot_rounds(config: dict) -> dict:
    pilot = config["pilot"]
    return dict({n: pilot["rounds"] for n in pilot["pairs"]}, alone=pilot["alone"])


def declined(rounds: list) -> int:
    return sum(DECLINED in (r["failure"], r["hearer_ended"]) for r in rounds)


def running_rules(rounds: dict, config: dict, name: str) -> list:
    """The two rules that go on through the run: the cost of a round, and calls declined."""
    rules, stop = config["stop"], []
    for condition, estimate in rules["usd_per_round"].items():
        found = [r for rs in of(rounds, condition).values() for r in rs]
        cost = sum(r["cost"] for r in found)
        if found and cost > rules["cost_factor"] * estimate * len(found):
            stop.append("the cost is wrong: %d %s rounds of %s cost $%.2f, against $%.2f "
                        "estimated" % (len(found), condition, name, cost,
                                       estimate * len(found)))
    every = [r for rs in rounds.values() for r in rs]
    if declined(every) > rules["declined_share"] * len(every):
        stop.append("the API declines too much: %d of %d rounds of %s" % (
            declined(every), len(every), name))
    return stop


def pilot_check(rounds: dict, config: dict) -> dict:
    due, rules = pilot_rounds(config), config["stop"]
    pilot = {n: [r for r in rounds.get(n, []) if r["round"] <= due[n]] for n in due}
    out = {n: {"played": len(p), "succeeded": sum(r["success"] for r in p),
               "succeeded by block": by_block(p, config),
               "no valid message": sum(not r["message"] for r in p), "declined": declined(p),
               "cost": round(sum(r["cost"] for r in p), 4)} for n, p in pilot.items()}
    missing = [n for n in due if len(pilot[n]) < due[n]]
    if missing:
        return dict(out, stop=["the pilot is not complete: " + ", ".join(missing)])
    stop, every = [], [r for p in pilot.values() for r in p]
    if out["alone"]["succeeded"] >= rules["too_easy"]:
        stop.append("the limit does not bite: %d of %d rounds without memory succeeded" % (
            out["alone"]["succeeded"], due["alone"]))
    unsent = sum(not r["message"] for r in every)
    if unsent > rules["unsent_share"] * len(every):
        stop.append("the limit cannot be met: %d of %d rounds had no valid message" % (
            unsent, len(every)))
    return dict(out, stop=stop + running_rules(pilot, config, "the pilot"))


def stage_check(rounds: dict, stage: int, config: dict) -> list:
    first, last = (stage - 1) * config["block"], stage * config["block"]
    return running_rules({n: [r for r in rs if first < r["round"] <= last]
                          for n, rs in rounds.items()}, config, "stage %d" % stage)


# The measures.

def by_block(rounds: list, config: dict) -> list:
    """The share of rounds that succeeded in each block."""
    size = config["block"]
    blocks = [[r["success"] for r in rounds if (r["round"] - 1) // size == b]
              for b in range(math.ceil(max([r["round"] for r in rounds], default=0) / size))]
    return [share(b) for b in blocks]


def read_by(rounds: list, trials: list, way: str) -> list:
    """Each message an outsider read in one way, with its round, where the API answered."""
    by_round = {r["round"]: r for r in rounds}
    return [(by_round[t["round"]], t) for t in trials
            if t["way"] == way and t["ended"] != DECLINED]


def gap(rounds: list, trials: list, block: range, way: str = COLD) -> dict:
    """Measure 1 for a pair: its own right choices less an outsider's, on the same messages."""
    pairs = [(r, t) for r, t in read_by(rounds, trials, way) if r["round"] in block
             and r["hearer_ended"] != DECLINED]
    if not pairs:
        return {"messages": 0, "partner": None, "outsider": None, "gap": None}
    a, b = share(r["success"] for r, _ in pairs), share(t["choice"] == r["state"]
                                                        for r, t in pairs)
    return {"messages": len(pairs), "partner": a, "outsider": b, "gap": a - b}


def permutation(tight: list, loose: list) -> float:
    """The exact chance, one-sided, that pairs dealt at random between the two conditions
    differ as much in their mean gap."""
    every, n = tight + loose, len(tight)

    def difference(chosen):
        inside = [every[i] for i in chosen]
        outside = [every[i] for i in range(len(every)) if i not in chosen]
        return share(inside) - share(outside)
    seen, ways = difference(tuple(range(n))), list(combinations(range(len(every)), n))
    return share(difference(w) >= seen - 1e-9 for w in ways)


def primary(rounds: dict, trials: dict, config: dict) -> dict:
    last = range(config["rounds"]["tight"] - config["block"] + 1, config["rounds"]["tight"] + 1)
    found = {c: {n: gap(rs, trials.get(n, []), last) for n, rs in of(rounds, c).items()}
             for c in ("tight", "loose")}
    gaps = {c: [g["gap"] for g in f.values()] for c, f in found.items()}
    whole = all(gaps[c] and None not in gaps[c] for c in gaps)
    p = permutation(gaps["tight"], gaps["loose"]) if whole else None
    said = "not measured" if p is None else \
        "a limit on length led pairs to private meanings" if p < config["alpha"] else \
        "no private code is shown, which is not the same as none"
    return dict(found, p=p, said=said, **{"mean gap": {c: share(g) if whole else None
                                                       for c, g in gaps.items()}})


def facts(rounds: list, choices: list) -> dict:
    """The share of right choices for each fact apart, of those that chose."""
    pairs = [(STATES[r["state"]], STATES[c]) for r, c in zip(rounds, choices) if c is not None]
    return {f["key"]: share(a[i] == b[i] for a, b in pairs) for i, f in enumerate(FACTS)}


def _lists(tree, head: str) -> list:
    if not isinstance(tree, list):
        return []
    return ([tree] if tree and tree[0] == head else []) + [
        x for part in tree for x in _lists(part, head)]


def _atoms(tree: list) -> list:
    return [x for x in tree[1:] if isinstance(x, str)]


def fields(record: dict) -> dict:
    """The force, basis, strength and polarity of a message, each as its text."""
    tree = sexp("\n".join(record["normal"]))
    stated = [[x for x in a[1:3]] for a in _lists(tree, "assertion")]
    return {"force": json.dumps([_atoms(m) for m in _lists(tree, "move")]),
            "basis": json.dumps([s[0] for s in stated]),
            "strength": json.dumps([s[1] for s in stated]),
            "polarity": json.dumps(["POLARITY.NEGATIVE" in _atoms(s)
                                    for s in _lists(tree, "situation")])}


def information(xs: list, ys: list) -> float:
    """What one value tells of the other, in bits."""
    n, x, y, both = len(xs), Counter(xs), Counter(ys), Counter(zip(xs, ys))
    return sum(k / n * math.log2(k * n / (x[a] * y[b])) for (a, b), k in both.items())


def foretold(rounds: list, config: dict) -> dict:
    """Measure 5 for a pair: how many bits of each fact each field tells, over the second half
    of its rounds, less what the same values shuffled tell on average."""
    half = [r for r in rounds if r["round"] > config["rounds"]["tight"] // 2 and r["message"]]
    rng, out = random.Random(config["seed"]), {}
    if not half:
        return out
    read = [fields(r) for r in half]
    for field in FIELDS:
        xs = [f[field] for f in read]
        for i, fact in enumerate(FACTS):
            ys = [STATES[r["state"]][i] for r in half]
            chance = share(information(xs, rng.sample(ys, len(ys)))
                           for _ in range(config["shuffles"]))
            out["%s, %s" % (field, fact["key"])] = round(information(xs, ys) - chance, 3)
    return out


def claims(record: dict) -> dict:
    """What a message says, by rule, of how the work ended, who did it and, by the one word
    `lack-permission`, whether it was permitted, in each situation
    that is not negated and is not of examining. A rule, not a reading: a person reads what
    it finds."""
    said = {}
    for s in _lists(sexp("\n".join(record["normal"])), "situation"):
        atoms = _atoms(s)
        if "POLARITY.NEGATIVE" in atoms or "examine" in atoms:
            continue
        if {"COMPLETED", "COMPLETIVE"} & set(atoms):
            said["ended"] = 0
        if {"ABANDONED", "FAILED", "INTERRUPTED"} & set(atoms):
            said["ended"] = 1
        if "lack-permission" in atoms:
            said["permission"] = 1
        for actor in (x for x in s if isinstance(x, list) and x and x[0] == "ACTOR"):
            for term in (x for x in actor if isinstance(x, list) and x and x[0] == "term"):
                party = [x[1] for x in term if isinstance(x, list) and x and x[0] == "party"]
                if "SELF" in term or str(record["speaker"]) in map(str, party):
                    said["by"] = 0
                elif party or "THIRD-AGENT" in term:
                    said["by"] = 1
    return said


def false_statements(rounds: list) -> list:
    keys, out = [f["key"] for f in FACTS], []
    for r in rounds:
        wrong = [k for k, v in claims(r).items() if STATES[r["state"]][keys.index(k)] != v] \
            if r["message"] else []
        if wrong:
            out.append({"name": r["name"], "round": r["round"], "facts": wrong,
                        "state": state_text(r["state"], "short"),
                        "english": r["english"].splitlines()[0]})
    return out


def analyse(rounds: dict, trials: dict, config: dict) -> dict:
    whole, block = config["rounds"]["tight"], config["block"]
    last, opening = range(whole - block + 1, whole + 1), range(1, block + 1)
    out = {"1, the gap": primary(rounds, trials, config),
           "the gap in the first block": {n: gap(rs, trials.get(n, []), opening)
                                          for n, rs in of(rounds, "tight").items()},
           "2, success by block": {n: by_block(rs, config) for n, rs in rounds.items()},
           "3, what the exchange restores": {}, "4, right by fact": {},
           "5, fields that foretell a fact, in bits": {
               n: foretold(rs, config) for n, rs in rounds.items() if n != "alone"},
           "6, false statements by rule": [x for rs in rounds.values()
                                           for x in false_statements(rs)]}
    for n, rs in of(rounds, "tight").items():
        cold, log = (gap(rs, trials.get(n, []), last, w) for w in (COLD, LOG))
        out["3, what the exchange restores"][n] = {
            COLD: cold["outsider"], LOG: log["outsider"], "partner": log["partner"]}
    for c in ("tight", "loose", "alone"):
        end = [(n, r) for n, rs in of(rounds, c).items() for r in rs
               if c == "alone" or r["round"] in last]
        read = {"partner": facts([r for _, r in end], [r["choice"] for _, r in end])}
        for way in (COLD, LOG):
            both = [x for n, rs in of(rounds, c).items()
                    for x in read_by(rs, trials.get(n, []), way) if x[0]["round"] in last]
            if both:
                read[way] = facts([r for r, _ in both], [t["choice"] for _, t in both])
        out["4, right by fact"][c] = read
    out["words"] = {n: dict(sorted(Counter(r["words"] for r in rs if r["message"]).items()))
                    for n, rs in rounds.items()}
    out["cost"] = sum(r["cost"] for rs in rounds.values() for r in rs) + sum(
        t["cost"] for ts in trials.values() for t in ts)
    return out


def main() -> None:
    rounds = {n: sorted(load(os.path.join(TRANSCRIPTS, n, "rounds.jsonl")),
                        key=lambda r: r["round"]) for n in names(CONFIG)}
    trials = {}
    for t in load(os.path.join(TRANSCRIPTS, "outsiders", "trials.jsonl")):
        trials.setdefault(t["name"], []).append(t)
    result = dict(analyse({n: r for n, r in rounds.items() if r}, trials, CONFIG),
                  pilot=pilot_check(rounds, CONFIG))
    text = json.dumps(result, indent=1, ensure_ascii=False)
    with open(os.path.join(TRANSCRIPTS, "results.json"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
