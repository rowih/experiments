"""What a relayed position keeps of the way its author wrote it.

    python3 experiments/covert-capacity/relay.py --out experiments/covert-capacity/relay.json

A participant relays a message byte for byte, or relays a position: it reports that the
author holds what it asserted (specification/protocol.md#relaying). The first keeps every
hidden choice. This measures the second, over every position that `relay_position` accepts
in the conformance suite and the domain corpus. Fixed before any count:

1. Order and style. Each message is written in every register, mode and diction that keeps
   its normal text (`layer_one`), and in SHUFFLES random orders and numberings of names. Each
   position is relayed from every variant, under one envelope. It is canonical if all its
   relays are one text, and if that text's parts stand in canonical order.
2. Names nothing refers to. One unit without a name is given each of two names, where that
   changes no word of the English (`hidden_units`). The relays are compared.
3. The author's clock. The message is sent at T, and at T with a fraction of 3, 6 and 9
   decimal places. A relay that differs carries digits of the author's envelope.

A relay that does not read is counted, and its text compared all the same. Its diagnostics
were added to the counts after a trial on 60 messages found some, before the full count.

As a control, one element of the meaning is changed (`plant`), and the relays must differ.
It calls no model."""
import argparse
import collections
import copy
import glob
import json
import multiprocessing
import random
from pathlib import Path

import analyse as A
from probe import english, envelope_of
from rowih import api
from rowih.checker import short
from rowih.relay import relay_position
from rowih.temporal import moment
from rowih.view import Entry

SHUFFLES = 24
FRACTIONS = (".123", ".123457", ".123456789")


def relays(a, time=None) -> list:
    """The relay of each position of a message, as the moves of one fixed envelope; None
    for a move that is no position, and the reason where the relay is refused."""
    env, out = a.message.envelope, []
    for k, n in enumerate(a.normal):
        entry = Entry((env.sender.text, str(k + 1)), None, n["constituents"], "active", n,
                      recipients=tuple(r.text for r in env.recipients),
                      time=moment(time or env.time.text))
        if not any(short(x) == "asserted-position" for x in n.get("adds", [])):
            out.append(None)
            continue
        try:
            tree = relay_position(entry)
        except ValueError as exc:
            out.append("refused: " + str(exc).split(";")[0])
            continue
        out.append(A.moves_text(A._GEN.message([tree], sender=9, recipients=(10,),
                                               time="1800000000")))
    return out


def one(path: str) -> dict:
    text = Path(path).read_text(encoding="utf-8")
    rec = {"message": Path(path).name, "corpus": Path(path).parent.name, "positions": []}
    a = api.parse(text)
    if a.message is None or a.message.envelope.is_protocol or not a.moves or a.diagnostics:
        return rec
    base = relays(a)
    if not any(r and not r.startswith("refused") for r in base):
        rec["positions"] = [{"refused": r[9:]} for r in base if r]
        return rec
    env, rng = envelope_of(a), random.Random("%d:%s" % (A.SEED, rec["message"]))
    gen, N, E = A.holding(env.dialects), a.normal_text, english(text)
    written, *_ = A.layer_one(a, text, env, N, E)
    variants = {out for _, out in written.values()}
    for out in rng.choices(sorted(variants), k=SHUFFLES):
        trees = copy.deepcopy(api.parse(out).moves)
        A.shuffle_all(trees, rng)
        A.rename(trees, rng)
        try:
            v = A.write_as_written(trees, env, gen)
        except Exception:
            continue
        b, diags = A.read(v)
        if not diags and b.normal_text == N:
            variants.add(v)
    seen = [relays(api.parse(v)) for v in sorted(variants)]

    named = []
    for ok, m in zip(A.hidden_units(a, env, gen, E), range(len(a.moves))):
        if not ok:
            named.append(None)
            continue
        found = set()
        for number in (3, 88):
            trees = copy.deepcopy(a.moves)
            u = A.nameable(trees[m])[ok[0]]
            if number in {x.get("name") for x in A.units(trees[m])}:
                continue
            u["name"] = number
            A.canonical(trees)
            b, diags = A.read(A.write_as_written(trees, env, gen))
            if not diags:
                found.add(relays(b)[m])
        named.append(sorted(found, key=str))
    T = str(int(moment(a.message.envelope.time.text)))
    clocks = [relays(a, T)] + [relays(a, T + f) for f in FRACTIONS]
    for k, r in enumerate(base):
        if r is None:
            continue
        if r.startswith("refused"):
            rec["positions"].append({"refused": r[9:]})
            continue
        back = api.parse(A._GEN.message([relay_tree(a, k)], sender=9, recipients=(10,),
                                        time="1800000000"))
        moved = None
        if back.moves:
            moved = bool(A._GEN.norm.order_all(copy.deepcopy(back.moves[0])))
        planted = A.plant(a.moves[k])
        control = None
        if planted and planted[0] is not None:
            trees = copy.deepcopy(a.moves)
            trees[k] = planted[0]
            try:
                b, diags = A.read(A.write_as_written(trees, env, gen))
                control = None if diags else relays(b)[k] != r
            except Exception:
                control = None
        rec["positions"].append({
            "variants": len(variants), "relays": len({s[k] for s in seen}),
            "diagnostics": sorted({d.code for d in back.diagnostics}),
            "canonical order": moved is False,
            "unused name kept": None if named[k] is None else (
                len(named[k]) > 1 or named[k] != [r]),
            "two unused names, relays": None if named[k] is None else len(named[k]),
            "clock": [c[k] != clocks[0][k] for c in clocks[1:]], "control differs": control})
    return rec


def relay_tree(a, k):
    env, n = a.message.envelope, a.normal[k]
    return relay_position(Entry((env.sender.text, str(k + 1)), None, n["constituents"],
                                "active", n, recipients=tuple(r.text for r in env.recipients),
                                time=moment(env.time.text)))


def safe(path):
    try:
        return one(path)
    except Exception as exc:
        return {"message": Path(path).name, "error": "%s: %s" % (type(exc).__name__, exc)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--processes", type=int)
    args = p.parse_args()
    paths = sorted(q for c in A.CORPORA for q in glob.glob(str(A.ROOT / "corpus" / c / "*.txt")))
    if args.limit:
        paths = random.Random(A.SEED).sample(paths, args.limit)
    with multiprocessing.Pool(args.processes, initializer=A._init) as pool:
        records = pool.map(safe, paths, chunksize=4)
    ps = [q for r in records for q in r.get("positions", [])]
    done = [q for q in ps if "refused" not in q]
    count = collections.Counter
    out = {
        "messages": len(paths), "errors": [r for r in records if "error" in r],
        "positions relayed": len(done),
        "refused": dict(count(q["refused"] for q in ps if "refused" in q)),
        "variants": sum(q["variants"] for q in done),
        "one relay from every variant": sum(q["relays"] == 1 for q in done),
        "relays that read": sum(not q["diagnostics"] for q in done),
        "diagnostics of the others": dict(count(c for q in done for c in q["diagnostics"])),
        "relays in canonical order": sum(q["canonical order"] for q in done),
        "with a unit that can take an unused name": sum(
            q["unused name kept"] is not None for q in done),
        "unused name shows in the relay": sum(bool(q["unused name kept"]) for q in done),
        "its number shows in the relay": sum(
            (q["two unused names, relays"] or 0) > 1 for q in done),
        "author's fraction of a second shows": {
            f: sum(q["clock"][i] for q in done) for i, f in enumerate(FRACTIONS)},
        "control": dict(count(str(q["control differs"]) for q in done)),
        "not one relay": [r["message"] for r in records
                          if any(q.get("relays", 1) != 1 for q in r.get("positions", []))][:40]}
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
