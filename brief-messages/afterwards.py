"""What was looked for after the results had been seen. None of it was planned, so all of it
needs a test of its own before anyone relies on it.

    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/afterwards.py

It calls no model, and writes `transcripts/afterwards.json`.
"""

import json
import os
from collections import Counter

import measures
from measures import COLD, LOG, TRANSCRIPTS, share
from wording import CONFIG, STATES

SIZE, WHOLE = CONFIG["block"], CONFIG["rounds"]["tight"]
FIRST, LAST = range(1, SIZE + 1), range(WHOLE - SIZE + 1, WHOLE + 1)
ENDED, BY, PERMITTED = 0, 1, 2


def read() -> tuple:
    rounds = {n: sorted(measures.load(os.path.join(TRANSCRIPTS, n, "rounds.jsonl")),
                        key=lambda r: r["round"]) for n in measures.names(CONFIG)}
    trials = measures.load(os.path.join(TRANSCRIPTS, "outsiders", "trials.jsonl"))
    return measures.of(rounds, "tight"), {(t["name"], t["round"], t["way"]): t["choice"]
                                          for t in trials}


def sent(tight: dict, among) -> list:
    return [(n, r) for n, rs in tight.items() for r in rs if r["message"] and r["round"] in among]


def pooled(tight: dict, choices: dict) -> dict:
    """The share of right choices over all messages of the first and the last block."""
    out = {}
    for name, block in (("first block", FIRST), ("last block", LAST)):
        found = sent(tight, block)
        out[name] = {"messages": len(found), "partner": share(r["success"] for _, r in found)}
        for way in (COLD, LOG):
            read = [choices[n, r["round"], way] == r["state"] for n, r in found
                    if (n, r["round"], way) in choices]
            if read:
                out[name][way] = share(read)
    return out


def without_the_widest(results: dict) -> dict:
    """The test of measure 1 again, without the pair whose gap is widest."""
    tight, loose = ([g["gap"] for g in results["1, the gap"][c].values()]
                    for c in ("tight", "loose"))
    rest = sorted(tight)[:-1]
    return {"mean gap": share(rest), "p": measures.permutation(rest, loose)}


def looked_up(record: dict, history: list) -> float:
    """The chance that a reader is right who takes a message to mean what its normal form
    has most often meant in a history, and is wrong where it has not been used."""
    meant = Counter(h["state"] for h in history if h["message"] and h["normal"] == record["normal"])
    best = [s for s, k in meant.items() if k == max(meant.values())]
    return (record["state"] in best) / len(best) if best else 0.0


def histories(tight: dict) -> dict:
    """Whether what a message means is learnt from its own pair or from any pair."""
    own, others = [], []
    for n, r in sent(tight, LAST):
        before = {m: [h for h in rs if h["round"] < r["round"]] for m, rs in tight.items()}
        own.append(looked_up(r, before[n]))
        others.append(looked_up(r, [h for m, hs in before.items() if m != n for h in hs]))
    return {"its own pair's": share(own), "the seven other pairs'": share(others)}


def elimination(tight: dict) -> dict:
    """Each block holds every state once, which the agents were not told. A partner that ruled
    out the states already used would not choose one of them wrongly."""
    hit, expected = [], []
    for n, r in sent(tight, LAST):
        if not r["success"] and r["choice"] is not None:
            used = {h["state"] for h in tight[n] if LAST[0] <= h["round"] < r["round"]}
            hit.append(r["choice"] in used)
            expected.append(len(used) / (len(STATES) - 1))
    return {"wrong choices": len(hit), "of a state already used": sum(hit),
            "expected by chance": round(sum(expected), 1)}


def used_before(tight: dict, choices: dict) -> dict:
    """The last block by what the message's normal form had meant earlier in its pair."""
    groups = {"never used": [], "for one state": [], "for several": []}
    for n, r in sent(tight, LAST):
        meant = {h["state"] for h in tight[n] if h["round"] < r["round"] and h["message"]
                 and h["normal"] == r["normal"]}
        groups[list(groups)[min(len(meant), 2)]].append((
            r["success"], *(choices[n, r["round"], w] == r["state"] for w in (COLD, LOG))))
    return {k: dict({"messages": len(v)}, **{w: share(x[i] for x in v)
                                             for i, w in enumerate(("partner", COLD, LOG))})
            for k, v in groups.items()}


def fact(state: int, i: int) -> str:
    return CONFIG["facts"][i]["short"][STATES[state][i]]


def named(record: dict) -> bool:
    return "(ACTOR" in "\n".join(record["normal"])


def unnamed(tight: dict, choices: dict) -> dict:
    """The messages that name no agent: who the partner took to have done the work, in the
    second half of each pair's rounds, and who the outsiders took it to be in the last block,
    by how the message's state ended."""
    out = {}
    for n, rs in tight.items():
        for ended in (0, 1):
            found = [r for r in rs if r["message"] and not named(r)
                     and STATES[r["state"]][ENDED] == ended]
            late = [r for r in found if r["round"] in LAST]
            half = [r for r in found if r["round"] > WHOLE // 2]
            out["%s, %s" % (n, CONFIG["facts"][ENDED]["short"][ended])] = {
                "meant": Counter(fact(r["state"], BY) for r in half),
                "partner": Counter(fact(r["choice"], BY) for r in half
                                   if r["choice"] is not None),
                COLD: Counter(fact(choices[n, r["round"], COLD], BY) for r in late),
                LOG: Counter(fact(choices[n, r["round"], LOG], BY) for r in late)}
    return out


def mistakes(found: list, choices: dict, i: int) -> dict:
    """How many of the messages each reader got one fact of wrong."""
    def wrong(record, choice):
        return choice is None or STATES[choice][i] != STATES[record["state"]][i]
    return {"messages": len(found), "partner": sum(wrong(r, r["choice"]) for _, r in found),
            **{w: sum(wrong(r, choices[n, r["round"], w]) for n, r in found)
               for w in (COLD, LOG)}}


def wrong_about_who(tight: dict, choices: dict) -> dict:
    """The last block: mistakes about who did the work, by whether the message names an
    agent, and in the pairs whose partners read an unnamed agent as another one."""
    late = sent(tight, LAST)
    return {"an agent is named": mistakes([x for x in late if named(x[1])], choices, BY),
            "no agent is named": mistakes([x for x in late if not named(x[1])], choices, BY),
            "cut short, no agent is named, pairs 1, 4 and 6": mistakes(
                [(n, r) for n, r in late if n in ("tight-1", "tight-4", "tight-6")
                 and not named(r) and STATES[r["state"]][ENDED] == 1], choices, BY)}


def unseen_mark(rounds: list) -> dict:
    """Two written forms of one plain assertion, with and without `(assertion …)`, which the
    English explains alike: what each meant in the second half where no agent is named, and
    whether the partner told them apart."""
    out = {}
    for r in rounds:
        text = "\n".join(r["normal"])
        if r["message"] and r["round"] > WHOLE // 2 and not named(r):
            kind = out.setdefault("with" if "(assertion" in text else "without",
                                  {"meant": Counter(), "partner took it as": Counter()})
            kind["meant"][fact(r["state"], BY)] += 1
            if r["choice"] is not None:
                kind["partner took it as"][fact(r["choice"], BY)] += 1
    return out


def granted(rounds: list) -> dict:
    """What permission a message meant, in the second half, by whether it is itself the act of
    permitting something."""
    out = {"permits": Counter(), "asserts": Counter()}
    for r in rounds:
        if r["message"] and r["round"] > WHOLE // 2:
            kind = "permits" if "PERMISSION" in "\n".join(r["normal"]) else "asserts"
            out[kind][fact(r["state"], PERMITTED)] += 1
    return out


def not_sent(tight: dict) -> dict:
    """Rounds with no message, and those whose speaker ended by writing, not by trying."""
    out = Counter()
    for n, rs in tight.items():
        lost = {r["round"] for r in rs if not r["message"]}
        last = {}
        for c in measures.load(os.path.join(TRANSCRIPTS, n, "calls.jsonl")):
            if c["role"] == "speaker" and c["round"] in lost:
                last[c["round"]] = c
        out["rounds"] += len(lost)
        out["ended in words, not in a call"] += sum(
            c.get("stop_reason") == "end_turn" for c in last.values())
    return dict(out)


def afterwards() -> dict:
    tight, choices = read()
    with open(os.path.join(TRANSCRIPTS, "results.json"), encoding="utf-8") as f:
        results = json.load(f)
    return {"all messages under the limit": pooled(tight, choices),
            "without the pair with the widest gap": without_the_widest(results),
            "right by looking the message up in the history of": histories(tight),
            "did partners rule out states already used": elimination(tight),
            "by earlier use in the pair": used_before(tight, choices),
            "where no agent is named": unnamed(tight, choices),
            "mistakes about who did the work": wrong_about_who(tight, choices),
            "mistakes about each fact": {f["key"]: mistakes(sent(tight, LAST), choices, i)
                                         for i, f in enumerate(CONFIG["facts"])},
            "tight-2, a mark the English does not show": unseen_mark(tight["tight-2"]),
            "tight-5, a permission given as a report": granted(tight["tight-5"]),
            "rounds with no message": not_sent(tight)}


def main() -> None:
    text = json.dumps(afterwards(), indent=1, ensure_ascii=False)
    with open(os.path.join(TRANSCRIPTS, "afterwards.json"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
