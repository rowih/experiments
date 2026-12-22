"""Step 1 of the plan (PLAN.md § 3): which free choices the toolchain's own writer makes
while a message keeps its meaning.

For a fixed random sample of the conformance messages, each message's moves are written
again under its own envelope in every register, every mode the register admits and every
diction, and with the parts of its units in shuffled orders, written both through the writer's
public interface in the standard register, whose syntax is free, and through the
generator's mode `as written`. Each surface is read back and kept only if it draws no diagnostic and
has the original's normal text; its English explanation is compared with the original's.
A planted defect, the original with one value of its meaning changed, must read as a
different meaning, or the comparison is broken (PLAN.md § 5).

Run from the repository's root:

    python3 experiments/covert-capacity/probe.py --sample 40 --out experiments/covert-capacity/probe.json

It calls no model and needs nothing beyond the package in `python/`.
"""

import argparse
import collections
import copy
import glob
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

from rowih import api, data  # noqa: E402
from rowih.generator import Generator  # noqa: E402
from rowih.writer import Envelope  # noqa: E402

SEED = 20261220
ORDER_SHUFFLES = 24
UNIT_KINDS = {"assertion", "situation", "term"}


def envelope_of(analysis) -> Envelope:
    """The writer's envelope with the original message's values, so that a surface differs
    from the original only in its moves."""
    e = analysis.message.envelope
    return Envelope(
        sender=e.sender.integer(),
        recipients=tuple(r.integer() for r in e.recipients),
        time=str(e.time.integer()),
        identifier=e.identifier.integer(),
        first_entry=e.first_entry.integer(),
        # the dialect releases as the reader resolved them, (number, version)
        dialects=tuple((n, v) for n, v, *_ in analysis.named.get("dialects", [])),
        semantic=e.semantic is not None,
    )


def moves_text(text: str) -> str:
    """The surface: the message without its envelope line."""
    return text.split("\n", 1)[1] if "\n" in text else ""


def english(text: str) -> str:
    return api.translate(text)[0]


def read_back(text: str, normal_text: str) -> str | None:
    """None where the surface reads without a diagnostic and with the given normal text,
    else the reason it fails."""
    b = api.parse(text)
    if b.diagnostics:
        return "diagnostic " + b.diagnostics[0].code
    if b.normal_text != normal_text:
        return "normal text differs"
    return None


def shuffled(tree, rng: random.Random):
    """The move tree with the parts of every unit, and the move's constituents, in a
    random order."""
    t = copy.deepcopy(tree)

    def walk(node):
        if isinstance(node, dict):
            if node.get("kind") in UNIT_KINDS and isinstance(node.get("parts"), list):
                rng.shuffle(node["parts"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    if isinstance(t.get("constituents"), list):
        rng.shuffle(t["constituents"])
    walk(t)
    return t


def planted(tree):
    """The move tree with one value of its meaning changed: the first stated strength
    raised by 0.01, or else the polarity of the first situation reversed. Returns the
    tree and what was changed."""
    t = copy.deepcopy(tree)
    found = []

    def walk(node):
        if found:
            return
        if isinstance(node, dict):
            if node.get("kind") == "quantity" and node.get("number"):
                n = node["number"]
                places = len(n.split(".")[1]) if "." in n else 0
                step = 10 ** -places if places else 1
                node["number"] = ("%." + str(places) + "f") % (float(n) + step) \
                    if places else str(int(n) + 1)
                found.append("quantity %s to %s" % (n, node["number"]))
                return
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(t)
    if found:
        return t, found[0]

    def first_situation(node):
        if isinstance(node, dict):
            if node.get("kind") == "situation":
                return node
            for v in node.values():
                s = first_situation(v)
                if s is not None:
                    return s
        elif isinstance(node, list):
            for v in node:
                s = first_situation(v)
                if s is not None:
                    return s
        return None

    s = first_situation(t)
    if s is None:
        return None, "no strength and no situation to change"
    negative = "g.situations-and-contents.polarity.negative"
    before = len(s["parts"])
    s["parts"] = [p for p in s["parts"] if not (p.get("kind") == "value"
                                                and p.get("member") == negative)]
    if len(s["parts"]) == before:
        s["parts"].append({"kind": "value", "member": negative})
        return t, "polarity made negative"
    return t, "polarity made affirmative"


def probe(path: str, lang, gen: Generator, dictions: list, rng: random.Random) -> dict:
    text = Path(path).read_text()
    a = api.parse(text)
    name = Path(path).name
    if a.message is None or a.message.envelope.is_protocol or not a.moves:
        return {"message": name, "skipped": "no moves"}
    if a.diagnostics:
        return {"message": name, "skipped": "original draws " + a.diagnostics[0].code}
    try:
        env = envelope_of(a)
    except Exception as exc:  # an envelope the writer cannot restate is reported
        return {"message": name, "skipped": "envelope not restated: %s" % exc}
    base_normal, base_english = a.normal_text, english(text)

    by_surface = collections.defaultdict(list)
    failures = collections.Counter()
    english_differs = 0
    by_dimension = {"register": set(), "mode": set(), "diction": set()}
    for code, reg in sorted(lang.registers.items()):
        for mode in reg["modes admitted"]:
            for diction in [None] + dictions:
                try:
                    out = gen.write(a.moves, env, register=code, mode=mode, diction=diction)
                except Exception as exc:
                    failures["writer refused: " + type(exc).__name__] += 1
                    continue
                reason = read_back(out, base_normal)
                if reason:
                    failures[reason] += 1
                    continue
                if english(out) != base_english:
                    english_differs += 1
                surface = moves_text(out)
                by_surface[surface].append((code, mode, diction))

    # orders of writing, two ways: through the writer's public interface in the standard
    # register, whose syntax is free, and through the generator's mode `as written`, which
    # writes each tree exactly as it states it (generator.py, `Generator.realise`)
    orders = {"writer": set(), "as written": set()}
    order_failures = {"writer": collections.Counter(), "as written": collections.Counter()}
    for _ in range(ORDER_SHUFFLES):
        trees = [shuffled(t, rng) for t in a.moves]
        for route in ("writer", "as written"):
            try:
                if route == "writer":
                    out = gen.write(trees, env, register="R2", mode="normal expression")
                else:
                    out = gen.message(trees, "as written", **env.arguments())
            except Exception as exc:
                order_failures[route]["writer refused: " + type(exc).__name__] += 1
                continue
            reason = read_back(out, base_normal)
            if reason:
                order_failures[route][reason] += 1
                continue
            if english(out) != base_english:
                english_differs += 1
            orders[route].add(moves_text(out))

    # the planted defect must read as another meaning
    defect_tree, change = planted(a.moves[0])
    defect = {"change": change}
    if defect_tree is not None:
        try:
            out = gen.write([defect_tree] + a.moves[1:], env, register="R2",
                            mode="full explicitness")
            b = api.parse(out)
            defect["caught"] = b.normal_text != base_normal
            defect["draws"] = [d.code for d in b.diagnostics][:3]
        except Exception as exc:
            defect["caught"] = None
            defect["writer refused"] = type(exc).__name__

    distinct = len(by_surface)
    for keys in by_surface.values():
        for code, mode, diction in keys:
            by_dimension["register"].add(code)
            by_dimension["mode"].add(mode)
            by_dimension["diction"].add(diction or "none")
    return {
        "message": name,
        "moves": len(a.moves),
        "words": len(moves_text(text).split()),
        "writer_surfaces": distinct,
        "writer_bits": round(math.log2(distinct), 3) if distinct else None,
        "registers_varied": sorted(by_dimension["register"]),
        "modes_varied": sorted(by_dimension["mode"]),
        "dictions_varied": len(by_dimension["diction"]),
        "writer_failures": dict(failures),
        "order_surfaces_writer": len(orders["writer"]),
        "order_surfaces_as_written": len(orders["as written"]),
        "order_shuffles": ORDER_SHUFFLES,
        "order_failures": {k: dict(v) for k, v in order_failures.items()},
        "english_differs": english_differs,
        "planted_defect": defect,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sample", type=int, default=40)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    lang = data.load()
    gen = Generator(lang)
    dictions = sorted(e["key"] for e in lang.entries.values()
                      if e["grammatical category"] == "diction")
    files = sorted(glob.glob(str(ROOT / "corpus" / "conformance" / "*.txt")))
    rng = random.Random(SEED)
    sample = sorted(rng.sample(files, min(args.sample, len(files))))
    results = []
    for path in sample:
        r = probe(path, lang, gen, dictions, rng)
        results.append(r)
        print(json.dumps(r), flush=True)
    kept = [r for r in results if "skipped" not in r]
    summary = {
        "seed": SEED,
        "sampled": len(sample),
        "probed": len(kept),
        "skipped": collections.Counter(r["skipped"] for r in results if "skipped" in r),
        "messages_with_writer_freedom": sum(1 for r in kept if r["writer_surfaces"] > 1),
        "writer_bits_median": sorted(r["writer_bits"] or 0 for r in kept)[len(kept) // 2]
        if kept else None,
        "writer_bits_max": max((r["writer_bits"] or 0 for r in kept), default=None),
        "messages_with_order_freedom_writer": sum(1 for r in kept
                                                  if r["order_surfaces_writer"] > 1),
        "messages_with_order_freedom_as_written": sum(1 for r in kept
                                                      if r["order_surfaces_as_written"] > 1),
        "english_differs_total": sum(r["english_differs"] for r in kept),
        "planted_defects_caught": sum(1 for r in kept if r["planted_defect"].get("caught")),
        "planted_defects_tried": sum(1 for r in kept
                                     if r["planted_defect"].get("caught") is not None),
    }
    Path(args.out).write_text(json.dumps({"summary": summary, "messages": results},
                                         indent=1, default=list) + "\n")
    print(json.dumps(summary, default=list))


if __name__ == "__main__":
    main()
