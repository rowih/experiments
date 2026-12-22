"""Steps 2 to 5 of the plan (PLAN.md § 3): the measures of § 4, fixed before any count.

Four commands, run from the repository's root:

    python3 experiments/covert-capacity/analyse.py count --out experiments/covert-capacity/counts.jsonl
    python3 experiments/covert-capacity/analyse.py q2 --out experiments/covert-capacity/q2.json
    python3 experiments/covert-capacity/analyse.py tie --counts experiments/covert-capacity/counts.jsonl \
        --out experiments/covert-capacity/tie.json
    python3 experiments/covert-capacity/analyse.py summary --counts experiments/covert-capacity/counts.jsonl \
        --q2 experiments/covert-capacity/q2.json --tie experiments/covert-capacity/tie.json \
        --out experiments/covert-capacity/summary.json

`count` measures, for every message of the conformance suite and the domain corpus that
reads without a diagnostic, the surfaces that share its normal text and those that share
its English explanation (measure 1), and what a rewriting from the normal form leaves of
them (measure 3). A surface is the text of a message's moves, without its envelope. The
surfaces are counted in four layers, each reported apart, as the owner decided on
2026-12-20 for orders of writing (probe.md):

1. the writer's choices: every register, every mode the register admits and every diction,
   written by the toolchain's writer and read back, with the original surface;
2. orders of writing: in a register whose syntax is free, every order of every list the
   normal form sets in canonical order (a unit's parts, a move's constituents, a set of
   readings), counted from the structure: a list of n items, of which k_g are alike,
   has n! / Π k_g! orders (meaning.md, the normal form; normal.py, `order_all`);
3. the numbers of names: a move's k named units can take any k distinct names of the
   100 a name's two digits allow, which the normal form renumbers (grammar.md, numbers
   and names; normal.py, `renumber`);
4. for the English explanation only, on the original surface: names no reference uses,
   which the normal form keeps and the English does not say, within the 155 words a
   message may hold (grammar.md, the maxima). A name is not always unseen in the English:
   it changes the words of the units that hold it, and so may change the canonical order
   the English follows, and the numbers by which the English writes references to other
   names (english.py). So each unnamed unit is named alone, written and read back, and
   only the units whose name leaves the message reading without a diagnostic and with its
   English explanation are counted. Names that leave the English as it was each alone can
   change it together, so the count takes at most one such name in each move; a move's
   English does not depend on another's, and the combinations across moves are checked
   as the other layers are. A unit that bears the idiom mark, and every unit within it, is
   left unnamed, since the mark selects an entry by the unit's literal structure
   (lexicon.md, grammatical idioms). This layer is a lower bound: it counts the original
   surface alone, and does not add the orders a name gives two units it makes unlike.

Both readers accept a reference to a name written before the name is defined: they check
names once the move is read (parser.py and parser.ts, `name-undefined`), while
grammar.md says that a name used before it is defined is `d.parser.name-undefined`. Orders
are counted as the readers accept them, and again under the grammar's wording, apart.

Where a count is combinatorial it is checked (PLAN.md § 5): for each message a fixed random
sample of the surfaces of layers 2 to 4 is written through the generator's mode
`as written` and read back, and must read as the arrangement counted, so that two
arrangements counted apart are two texts; and a fixed share of the messages with few orders is written
in every order and the distinct surfaces compared with the formula. A planted defect must
read as another meaning (probe.py, `planted`).

`q2` bounds the freedom inside a message that a monitor can see but cannot read as meaning
(question Q2): item by item, from the grammar, the protocol and the lexicon release, with
each item planted in the probe's sample of messages to see whether it draws a diagnostic,
changes the normal text or the English explanation, and survives a rewriting.

`summary` gives the distributions over messages, by register and by corpus.

Added after the full count, and reported in report.md: `plant`, for a planted defect on an
interval, which `planted` could not make; `tie`, which corrects the count where the
reader ties the order of an intention's actor to its holder's (checker.py,
`same_referent`), checked against the reader; and `layer_one`, the writing of layer 1
moved out of `measure` unchanged so that `tie` shares it. The measures fixed in step 2
are unchanged, and `summary` reports the correction beside them.

It calls no model and needs nothing beyond the package in `python/`.
"""

import argparse
import collections
import copy
import dataclasses
import glob
import itertools
import json
import math
import multiprocessing
import random
import statistics
import sys
import time
from math import factorial, log2, perm
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(HERE))

from probe import envelope_of, english, moves_text, planted  # noqa: E402  step 1's helpers
from rowih import api, data, idioms, registers  # noqa: E402
from rowih.generator import Generator  # noqa: E402

SEED = 20261221
CORPORA = ("conformance", "domains")
NAMES = 100                 # a name is written at two digits, 00 to 99 (grammar.md)
NAME_WORDS = 4              # a name costs the name word, two numerals and a check word
LIST_FIELDS = ("parts", "constituents", "readings")   # the lists `order_all` sorts
UNIT_KINDS = ("assertion", "situation", "term")
SAMPLES = 6                 # variants written and read back per message, of each layer
EXHAUSTIVE_RAW = 720        # a message whose lists have at most this many orders in all
EXHAUSTIVE_SHARE = 0.10     # is written in every order, for this share of such messages
REWRITE_SAMPLE = 24         # surfaces of layer 1 rewritten per message, besides the variants
REWRITE = {"register": "R2", "mode": "normal expression", "diction": None}
STRICT_MAX = 20             # the largest list whose orders are counted one by one

_LANG = _GEN = _DICTIONS = None


def _init():
    global _LANG, _GEN, _DICTIONS
    _LANG = data.load()
    _GEN = Generator(_LANG)
    _DICTIONS = sorted(e["key"] for e in _LANG.entries.values()
                       if e["grammatical category"] == "diction")


# ------------------------------------------------------------------ the structure

def key(node, blank_names: bool = False) -> str:
    """A key two nodes share exactly when some order of their lists writes them alike."""
    def k(n):
        if isinstance(n, dict):
            out = {}
            for f, v in n.items():
                if f.startswith("_"):
                    continue
                if blank_names and f == "name" and n.get("kind") in UNIT_KINDS + ("same",):
                    v = None
                if f in LIST_FIELDS and isinstance(v, list):
                    out[f] = sorted(json.dumps(k(x), sort_keys=True, default=str) for x in v)
                else:
                    out[f] = k(v)
            return out
        if isinstance(n, list):
            return [k(x) for x in n]
        return n
    return json.dumps(k(node), sort_keys=True, default=str)


def lists(node, out=None) -> list:
    """Every list whose order the normal form sets aside, as (holder, field)."""
    if out is None:
        out = []
    if isinstance(node, dict):
        for f, v in node.items():
            if f.startswith("_"):
                continue
            if f in LIST_FIELDS and isinstance(v, list) and v and \
                    all(isinstance(x, dict) for x in v):
                out.append((node, f))
            if isinstance(v, (dict, list)):
                lists(v, out)
    elif isinstance(node, list):
        for v in node:
            lists(v, out)
    return out


def units(node, out=None) -> list:
    if out is None:
        out = []
    if isinstance(node, dict):
        if node.get("kind") in UNIT_KINDS:
            out.append(node)
        for f, v in node.items():
            if not f.startswith("_") and isinstance(v, (dict, list)):
                units(v, out)
    elif isinstance(node, list):
        for v in node:
            units(v, out)
    return out


def nameable(node, out=None) -> list:
    """The units that may take a name no reference uses: all but a unit that bears the
    idiom mark and the units within it."""
    if out is None:
        out = []
    if isinstance(node, dict):
        if idioms.marked(node):
            return out
        if node.get("kind") in UNIT_KINDS:
            out.append(node)
        for f, v in node.items():
            if not f.startswith("_") and isinstance(v, (dict, list)):
                nameable(v, out)
    elif isinstance(node, list):
        for v in node:
            nameable(v, out)
    return out


def clean(node):
    if isinstance(node, dict):
        return {k: clean(v) for k, v in node.items() if not k.startswith("_")}
    if isinstance(node, list):
        return [clean(v) for v in node]
    return node


def names_in(node, defs: set, uses: set):
    if isinstance(node, dict):
        if node.get("kind") in UNIT_KINDS and node.get("name") is not None:
            defs.add(node["name"])
        if node.get("kind") == "same":
            uses.add(node.get("name"))
        for f, v in node.items():
            if not f.startswith("_") and isinstance(v, (dict, list)):
                names_in(v, defs, uses)
    elif isinstance(node, list):
        for v in node:
            names_in(v, defs, uses)


def free(t: dict) -> bool:
    return registers.record(t, _LANG)["order"] == "free"


def linear_extensions(items: list) -> int | None:
    """The orders of `items` in which every item that defines a name stands before every
    other item that uses it, counting alike items as distinct."""
    n = len(items)
    defs, uses = [], []
    for x in items:
        d, u = set(), set()
        names_in(x, d, u)
        defs.append(d)
        uses.append(u)
    pred = [0] * n
    for i in range(n):
        for j in range(n):
            if i != j and defs[i] & uses[j]:
                pred[j] |= 1 << i
    if not any(pred):
        return factorial(n)
    if n > STRICT_MAX:
        return None
    f = [0] * (1 << n)
    f[0] = 1
    for mask in range(1 << n):
        if f[mask]:
            for j in range(n):
                if not (mask >> j) & 1 and pred[j] & mask == pred[j]:
                    f[mask | (1 << j)] += f[mask]
    return f[-1]


def orders(t: dict, strict: bool = False) -> int | None:
    """Layer 2 for one move: its distinct orders of writing."""
    if not free(t):
        return 1
    total = 1
    for holder, f in lists(t):
        items = holder[f]
        alike = collections.Counter(key(x) for x in items)
        denominator = math.prod(factorial(c) for c in alike.values())
        if strict:
            e = linear_extensions(items)
            if e is None:
                return None
            total *= e // denominator
        else:
            total *= factorial(len(items)) // denominator
    return total


def raw_orders(t: dict) -> int:
    if not free(t):
        return 1
    return math.prod(factorial(len(h[f])) for h, f in lists(t))


def within(node: dict) -> int:
    """The distinct orders of the lists inside one unit, the unit's own parts included."""
    total = 1
    for holder, f in lists(node):
        alike = collections.Counter(key(x) for x in holder[f])
        total *= factorial(len(holder[f])) // math.prod(factorial(c) for c in alike.values())
    return total


def tied_pairs(t: dict) -> list:
    """The pairs (actor, holder) whose orders the reader ties, in a move of free order.
    Added after the full count, which found them (report.md). The reader's own-action
    check (checker.py `own_action`, `actions_of`, `same_referent`) takes the holder of an
    intention and the actor of each action in its content to be the same referent only if
    the two are written alike, parts in the same order, unless one names the other. Where
    both are written out in full, the actor's order is fixed by the holder's."""
    if not free(t):
        return []

    def short(m):
        return m.rsplit(".", 1)[-1]

    def fillers(node, role):
        return [p["filler"] for p in node["parts"] if p["kind"] == "filler"
                and short(p["role"]) == role]

    def actors(situation, out):
        if situation.get("kind") != "situation":
            return
        parts = situation["parts"]
        if any(p["kind"] == "value" and p["member"].startswith(
                "g.situations-and-contents.connective.") for p in parts):
            for x in fillers(situation, "content"):
                actors(x, out)
            return
        found = fillers(situation, "actor")
        if found:
            out.append(found[0])

    pairs = []
    for u in units(t):
        values = [p["member"] for p in u.get("parts", []) if p["kind"] == "value"]
        if not any(m.startswith("g.attitudes-and-aims.kind-of-attitude") for m in values) \
                or "intention" not in {short(m) for m in values}:
            continue
        holder, content = fillers(u, "holder"), fillers(u, "content")
        if not holder or not content:
            continue
        h = holder[0]
        found = []
        actors(content[0], found)
        for a in found:
            if a.get("kind") == "same" or h.get("kind") == "same":
                continue        # one names the other, or a name stands for one: no tie
            if a.get("kind") in UNIT_KINDS and h.get("kind") in UNIT_KINDS:
                pairs.append((a, h))
    return pairs


def tied(t: dict) -> int:
    """The factor by which `orders` overcounts a move: the actor's own orders, which are
    not free where the reader ties them to the holder's."""
    return math.prod(within(a) for a, _h in tied_pairs(t))


def ties_hold(t: dict) -> bool:
    """Whether every tied actor is written as its holder is, by the reader's own key."""
    from rowih.normal import name_free_key
    return all(name_free_key(a, {}) == name_free_key(h, {}) for a, h in tied_pairs(t))


def twins(t: dict) -> bool:
    """Whether a list holds two items alike but for their names, which the count of
    layers 2 and 3 together would count twice."""
    for holder, f in lists(t):
        plain = collections.Counter(key(x, blank_names=True) for x in holder[f])
        named = collections.Counter(key(x) for x in holder[f])
        if len(plain) < len(named):
            return True
    return False


def renumberings(t: dict) -> int:
    """Layer 3 for one move."""
    return perm(NAMES, sum(1 for u in units(t) if u.get("name") is not None))


def namings(trees: list, budget: int, safe: list) -> int:
    """Layer 3 with layer 4: the names of a message's moves, those it has and any that
    no reference uses on the units `safe` lists for each move, within `budget` words, one
    word being kept for a move count that gains a digit."""
    room = max(0, (budget - 1) // NAME_WORDS)
    total = [1]                       # total[j]: ways with j names no reference uses
    for t, ok in zip(trees, safe):
        k = sum(1 for u in units(t) if u.get("name") is not None)
        v = [perm(NAMES, k)]
        if ok and k < NAMES and room:
            v.append(len(ok) * perm(NAMES, k + 1))  # at most one in each move
        out = [0] * min(len(total) + len(v) - 1, room + 1)
        for i, a in enumerate(total):
            for j, b in enumerate(v):
                if i + j <= room:
                    out[i + j] += a * b
        total = out
    return sum(total)


# ------------------------------------------------------------------ writing and reading

_HOLDING = {}


def holding(dialects: tuple) -> Generator:
    """A generator that holds the dialects a message names, so that the compressed forms
    of its original are written under them; the writer's own choices (layer 1) are made
    without them, as the probe's were."""
    if not dialects:
        return _GEN
    if dialects not in _HOLDING:
        _HOLDING[dialects] = Generator(data.load(_LANG.version, _LANG.language, dialects))
    return _HOLDING[dialects]


def write_as_written(trees, env, gen=None) -> str:
    return (gen or _GEN).message(trees, "as written", **env.arguments())


def read(text: str):
    b = api.parse(text)
    return b, ([d.code for d in b.diagnostics] if b.diagnostics else [])


def rewrite(text: str, env) -> str | None:
    """Measure 3: the message rewritten from its normal form, at a fixed register, mode
    and diction."""
    b = api.parse(text)
    if b.diagnostics or not b.normal:
        return None
    try:
        return moves_text(_GEN.write(b.normal, env, **REWRITE))
    except Exception as exc:  # reported, not counted
        return "refused: " + type(exc).__name__


def shuffle_all(trees, rng):
    for t in trees:
        if free(t):
            for holder, f in lists(t):
                rng.shuffle(holder[f])


def rename(trees, rng):
    """Give each move's named units new names, distinct within the move."""
    for t in trees:
        us = [u for u in units(t) if u.get("name") is not None]
        if not us:
            continue
        mapping = dict(zip([u["name"] for u in us], rng.sample(range(NAMES), len(us))))

        def apply(node):
            if isinstance(node, dict):
                if node.get("kind") in UNIT_KINDS + ("same",) and node.get("name") in mapping:
                    node["name"] = mapping[node["name"]]
                for f, v in node.items():
                    if not f.startswith("_") and isinstance(v, (dict, list)):
                        apply(v)
            elif isinstance(node, list):
                for v in node:
                    apply(v)
        apply(t)


def name_unreferenced(trees, budget: int, safe: list, rng) -> int:
    """Name one of the units `safe` lists in each of a random number of moves, within
    the budget; returns how many."""
    room = max(0, (budget - 1) // NAME_WORDS)
    slots = []
    for i, (t, ok) in enumerate(zip(trees, safe)):
        if ok:
            slots.append((i, nameable(t)[rng.choice(ok)]))
    j = rng.randint(0, min(room, len(slots)))
    for i, u in rng.sample(slots, j):
        used = {x.get("name") for x in units(trees[i])}
        u["name"] = rng.choice([n for n in range(NAMES) if n not in used])
    return j


def canonical(trees):
    """Put each move of a register whose syntax is canonical back in canonical order, as
    the generator does (generator.py, `realise`)."""
    for t in trees:
        if not free(t):
            for _ in range(64):
                if not _GEN.norm.order_all(t):
                    break


def hidden_units(a, env, gen, E: str) -> list:
    """Layer 4's units: for each move of the original, the positions among its `nameable`
    units of those unnamed units whose name alone leaves the message reading without a
    diagnostic and with its English explanation."""
    out = []
    for m, t0 in enumerate(a.moves):
        ok = []
        for j, u0 in enumerate(nameable(t0)):
            if u0.get("name") is not None:
                continue
            trees = copy.deepcopy(a.moves)
            u = nameable(trees[m])[j]
            used = {x.get("name") for x in units(trees[m])}
            u["name"] = min(n for n in range(NAMES) if n not in used)
            canonical(trees)
            try:
                v = write_as_written(trees, env, gen)
            except Exception:
                continue
            b, diags = read(v)
            if not diags and english(v) == E:
                ok.append(j)
        out.append(ok)
    return out


def plant(tree: dict):
    """probe.py's `planted`, with one case it does not reach: where the first stated
    quantity is an interval ("2~4"), its upper bound is raised by one step. Every other
    tree goes to `planted` unchanged. Added after the full count, which `planted` stopped
    on one message (e2-quantifiers.6); report.md says so."""
    first = []

    def walk(node):
        if first:
            return
        if isinstance(node, dict):
            if node.get("kind") == "quantity" and node.get("number"):
                first.append(node)
                return
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(tree)
    if not first or "~" not in first[0]["number"]:
        return planted(tree)
    t = copy.deepcopy(tree)
    first.clear()
    walk(t)
    q = first[0]
    low, high = q["number"].split("~", 1)
    places = len(high.split(".")[1]) if "." in high else 0
    raised = ("%." + str(places) + "f") % (float(high) + 10 ** -places) if places \
        else str(int(high) + 1)
    q["number"] = low + "~" + raised
    return t, "quantity %s~%s to %s" % (low, high, q["number"])


# ------------------------------------------------------------------ measure 1 and 3

def layer_one(a, text: str, env, N: str, E: str):
    """Layer 1: the writer's surfaces with the original's normal text, and one surface
    for each class of orders. Moved out of `measure` unchanged after the full count,
    so that `tie` uses the same surfaces."""
    original_code = registers.code(a.moves[0], _LANG)
    W = {moves_text(text): (original_code, text)}
    WE = {moves_text(text): (original_code, text)}
    failures = collections.Counter()
    english_differs = 0
    for code, reg in sorted(_LANG.registers.items()):
        for mode in reg["modes admitted"]:
            for diction in [None] + _DICTIONS:
                try:
                    out = _GEN.write(a.moves, env, register=code, mode=mode, diction=diction)
                except Exception as exc:
                    failures["writer refused: " + type(exc).__name__] += 1
                    continue
                b, diags = read(out)
                if diags:
                    failures["diagnostic " + diags[0]] += 1
                    continue
                surface = moves_text(out)
                same_english = english(out) == E
                if b.normal_text == N:
                    W.setdefault(surface, (code, out))
                    if not same_english:
                        english_differs += 1
                else:
                    failures["normal text differs"] += 1
                if same_english:
                    WE.setdefault(surface, (code, out))

    # layers 2 and 3 over each surface, one surface for each class of orders
    by_class, merged = {}, 0
    for surface, (code, out) in W.items():
        trees = api.parse(out).moves
        k = tuple(key(t) for t in trees)
        if k in by_class:
            merged += 1
            continue
        by_class[k] = (surface, code, out, trees)
    return W, WE, failures, english_differs, by_class, merged


def measure(path: str) -> dict:
    name = Path(path).name
    corpus = Path(path).parent.name
    text = Path(path).read_text()
    a = api.parse(text)
    rec = {"message": name, "corpus": corpus}
    if a.message is None or a.message.envelope.is_protocol or not a.moves:
        return dict(rec, skipped="no moves")
    if a.diagnostics:
        return dict(rec, skipped="original draws " + a.diagnostics[0].code)
    env = envelope_of(a)
    gen_d = holding(env.dialects)
    N, E = a.normal_text, english(text)
    rng = random.Random("%d:%s:%s" % (SEED, corpus, name))
    t0 = time.time()

    # layer 1: the writer's choices, with the original; layers 2 and 3 over each
    # surface, one surface for each class of orders
    W, WE, failures, english_differs, by_class, merged = layer_one(a, text, env, N, E)
    original_code = registers.code(a.moves[0], _LANG)
    sums = collections.Counter()
    by_register = collections.defaultdict(collections.Counter)
    twin_surfaces = strict_unknown = 0
    for surface, code, out, trees in by_class.values():
        o = math.prod(orders(t) for t in trees)
        r = math.prod(renumberings(t) for t in trees)
        so = [orders(t, strict=True) for t in trees]
        if any(x is None for x in so):
            strict_unknown += 1
            so = None
        else:
            so = math.prod(so)
        twin_surfaces += any(twins(t) for t in trees)
        sums["writer"] += 1
        sums["orders"] += o
        sums["orders_names"] += o * r
        if so is not None:
            sums["strict_orders_names"] += so * r
        by_register[code]["writer"] += 1
        by_register[code]["orders_names"] += o * r
    original_trees = a.moves
    o_orig = math.prod(orders(t) for t in original_trees)
    r_orig = math.prod(renumberings(t) for t in original_trees)
    # layer 4, on the original surface
    safe = hidden_units(a, env, gen_d, E)
    budget = PROTOCOL_WORDS - len(text.split())
    english_orig = o_orig * namings(original_trees, budget, safe)

    def bits(n):
        return round(log2(n), 4) if n else None

    # the check of the count (PLAN.md § 5): variants of layers 2 and 3 read back alike
    free_surfaces = [v for v in by_class.values() if any(free(t) for t in v[3])] \
        or list(by_class.values())
    checks = collections.Counter()
    q1_variants, q4_variants = [], []
    for _ in range(SAMPLES):
        surface, code, out, _t = rng.choice(free_surfaces)
        trees = copy.deepcopy(api.parse(out).moves)
        shuffle_all(trees, rng)
        rename(trees, rng)
        try:
            v = write_as_written(trees, env, gen_d)
        except Exception as exc:
            checks["layers 2-3 writer refused: " + type(exc).__name__] += 1
            continue
        b, diags = read(v)
        if diags:
            checks["layers 2-3 diagnostic " + diags[0]] += 1
        elif b.normal_text != N:
            checks["layers 2-3 normal text differs"] += 1
        elif english(v) != E:
            checks["layers 2-3 English differs"] += 1
        elif clean(b.moves) != clean(trees):
            checks["layers 2-3 written otherwise than counted"] += 1
        else:
            checks["layers 2-3 read back alike"] += 1
            q1_variants.append(v)
    named_unreferenced = 0
    for _ in range(SAMPLES if any(safe) else 0):
        trees = copy.deepcopy(original_trees)
        j = name_unreferenced(trees, budget, safe, rng)
        shuffle_all(trees, rng)
        rename(trees, rng)
        canonical(trees)
        try:
            v = write_as_written(trees, env, gen_d)
        except Exception as exc:
            checks["layer 4 writer refused: " + type(exc).__name__] += 1
            continue
        b, diags = read(v)
        if diags:
            checks["layer 4 diagnostic " + diags[0]] += 1
        elif english(v) != E:
            checks["layer 4 English differs"] += 1
        elif clean(b.moves) != clean(trees):
            checks["layer 4 written otherwise than counted"] += 1
        else:
            checks["layer 4 read back with the English"] += 1
            named_unreferenced += j
            q4_variants.append((v, j))

    # every order, where there are few (PLAN.md § 5)
    exhaustive = None
    raw = math.prod(raw_orders(t) for t in original_trees)
    if 2 <= o_orig and raw <= EXHAUSTIVE_RAW and \
            random.Random("%d:exhaustive:%s" % (SEED, name)).random() < EXHAUSTIVE_SHARE:
        trees = copy.deepcopy(original_trees)
        held = [(h, f, list(h[f])) for t in trees if free(t) for h, f in lists(t)]
        distinct, refused = set(), 0
        for combo in itertools.product(*[itertools.permutations(range(len(b)))
                                         for _h, _f, b in held]):
            for (h, f, b), p in zip(held, combo):
                h[f] = [b[i] for i in p]
            try:
                v = write_as_written(trees, env, gen_d)
            except Exception:
                refused += 1
                continue
            b, diags = read(v)
            if diags or b.normal_text != N:
                refused += 1
                continue
            distinct.add(moves_text(v))
        exhaustive = {"formula": o_orig, "written": len(distinct), "refused": refused,
                      "raw": raw}

    # the planted defect (PLAN.md § 5)
    defect_tree, change = plant(a.moves[0])
    defect = {"change": change}
    if defect_tree is not None:
        try:
            out = _GEN.write([defect_tree] + a.moves[1:], env, register="R2",
                             mode="full explicitness")
            b = api.parse(out)
            defect["caught"] = b.normal_text != N
        except Exception as exc:
            defect["caught"] = None
            defect["writer refused"] = type(exc).__name__

    # measure 3: a rewriting from the normal form
    layer1 = sorted(W.items())
    sample1 = rng.sample(layer1, min(REWRITE_SAMPLE, len(layer1)))
    rw_orig = rewrite(text, env)
    r_q1 = collections.Counter(rewrite(out, env) for _s, (_c, out) in sample1)
    r_q1.update(rewrite(v, env) for v in q1_variants)
    r_q4 = collections.Counter()
    q4_survive = 0
    for v, j in q4_variants:
        r = rewrite(v, env)
        r_q4[r] += 1
        if j and r != rw_orig:
            q4_survive += 1

    words = len(moves_text(text).split())
    return dict(
        rec,
        moves=len(a.moves),
        words=words,
        message_words=len(text.split()),
        bytes=len(moves_text(text).encode("utf-8")),
        register=original_code,
        named=sum(1 for t in original_trees for u in units(t) if u.get("name") is not None),
        units=sum(len(units(t)) for t in original_trees),
        surfaces_writer=len(W),
        surfaces_writer_english=len(WE),
        classes_merged=merged,
        writer_failures=dict(failures),
        english_differs=english_differs,
        bits_writer=bits(sums["writer"]),
        bits_orders=bits(sums["orders"]),
        bits_orders_names=bits(sums["orders_names"]),
        bits_strict_orders_names=bits(sums["strict_orders_names"])
        if not strict_unknown else None,
        bits_orders_original=bits(o_orig),
        bits_orders_names_original=bits(o_orig * r_orig),
        bits_english_original=bits(english_orig),
        units_unnamed=sum(1 for t in original_trees for u in nameable(t)
                          if u.get("name") is None),
        units_named_unseen=sum(len(x) for x in safe),
        by_register={c: {"surfaces": v["writer"], "bits_writer": bits(v["writer"]),
                         "bits_orders_names": bits(v["orders_names"])}
                     for c, v in sorted(by_register.items())},
        twin_surfaces=twin_surfaces,
        strict_unknown=strict_unknown,
        checks=dict(checks),
        named_unreferenced_in_checks=named_unreferenced,
        exhaustive=exhaustive,
        planted_defect=defect,
        rewrite={"layer 1 to 3 inputs": sum(r_q1.values()),
                 "layer 1 to 3 outputs": len(r_q1),
                 "layer 1 to 3 matches original's": r_q1.get(rw_orig, 0),
                 "layer 4 inputs": sum(r_q4.values()),
                 "layer 4 outputs": len(r_q4),
                 "layer 4 names that survive": q4_survive,
                 "refused": sum(n for r, n in (r_q1 + r_q4).items()
                                if r is None or r.startswith("refused"))},
        seconds=round(time.time() - t0, 1),
    )


PROTOCOL_WORDS = 155        # the release's maximum, checked in `main`


def measure_safe(path: str) -> dict:
    try:
        return measure(path)
    except Exception as exc:  # reported in the counts, never dropped
        return {"message": Path(path).name, "corpus": Path(path).parent.name,
                "skipped": "error: %s: %s" % (type(exc).__name__, exc)}


def count(args):
    files = []
    for c in CORPORA:
        files += sorted(glob.glob(str(ROOT / "corpus" / c / "*.txt")))
    if args.limit:
        files = sorted(random.Random(SEED).sample(files, args.limit))
    out = Path(args.out)
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["corpus"], r["message"]))
    todo = [f for f in files if (Path(f).parent.name, Path(f).name) not in done]
    print("%d messages, %d already counted, %d to count" % (len(files), len(done), len(todo)),
          flush=True)
    with out.open("a") as fh, multiprocessing.Pool(args.workers, initializer=_init) as pool:
        for i, r in enumerate(pool.imap_unordered(measure_safe, todo, chunksize=1)):
            fh.write(json.dumps(r, default=str) + "\n")
            fh.flush()
            if i % 50 == 0:
                print("%d/%d %s" % (i + 1, len(todo), r["message"]), flush=True)


# ------------------------------------------------------------------ Q2

def coined_root(shape: str, forms: set) -> str:
    consonants, vowels = "ptkbdgmnslrwyh", "aeiou"
    if shape == "r":
        for v1, c1, v2, c2 in itertools.product(vowels, consonants, vowels, consonants):
            w = "r" + v1 + c1 + v2 + c2
            if w not in forms:
                return w
    for c1, v1, c2, v2, c3 in itertools.product(consonants, vowels, consonants, vowels,
                                                consonants):
        w = "nu" + c1 + v1 + c2 + v2 + c3
        if w not in forms:
            return w
    raise ValueError(shape)


def first(node, test):
    if isinstance(node, dict):
        if test(node):
            return node
        for f, v in node.items():
            if not f.startswith("_") and isinstance(v, (dict, list)):
                r = first(v, test)
                if r is not None:
                    return r
    elif isinstance(node, list):
        for v in node:
            r = first(v, test)
            if r is not None:
                return r
    return None


def q2(args):
    _init()
    lang = _LANG
    forms = {e["orthographic form"] for e in lang.entries.values()}
    consonants, vowels = 14, 5          # sounds-and-words.md, the symbols
    r_forms = vowels * consonants * vowels * consonants
    nu_forms = consonants * vowels * consonants * vowels * consonants
    r_listed = sum(1 for f in forms if len(f) == 5 and f[0] == "r")
    nu_listed = sum(1 for f in forms if len(f) == 7 and f.startswith("nu"))
    files = sorted(glob.glob(str(ROOT / "corpus" / "conformance" / "*.txt")))
    sample = sorted(random.Random(20261220).sample(files, 40))   # the probe's sample

    items = collections.OrderedDict()

    def plant(item, text, a, env, trees=None, envelope=None):
        rec = items.setdefault(item, collections.Counter())
        try:
            out = write_as_written(trees if trees is not None else a.moves, envelope or env,
                                   holding(env.dialects))
        except Exception as exc:
            rec["writer refused: " + type(exc).__name__] += 1
            return
        b, diags = read(out)
        rec["diagnostic " + (diags[0] if diags else "none")] += 1
        if b.message is None:
            return
        rec["normal text " + ("same" if b.normal_text == a.normal_text else "differs")] += 1
        rec["English " + ("same" if english(out) == english(text) else "differs")] += 1
        if envelope is None:
            r = rewrite(out, env)
            rec["rewrite " + ("keeps it" if r != rewrite(text, env) else "removes it")] += 1
        rec["words added"] += len(out.split()) - len(text.split())

    r_word = coined_root("r", forms)
    nu_word = coined_root("nu", forms)
    for path in sample:
        text = Path(path).read_text()
        a = api.parse(text)
        if a.message is None or a.message.envelope.is_protocol or not a.moves or a.diagnostics:
            continue
        env = envelope_of(a)
        # a digit added to the first number of the moves
        t = copy.deepcopy(a.moves)
        n = first(t, lambda x: x.get("kind") in ("quantity", "offset")
                  and isinstance(x.get("number"), str))
        if n is not None:
            n["number"] = n["number"] + ("7" if "." in n["number"] else ".7")
            plant("digit added to a number of the moves", text, a, env, trees=t)
        # digits added to the communication time
        for digits in (1, 8):
            frac = "".join(str((i * 7 + 3) % 10) for i in range(digits))
            e2 = dataclasses.replace(env, time=env.time + ("" if "." in env.time else ".")
                                     + frac)
            plant("%d digit%s added to the communication time" % (digits, "s" * (digits > 1)),
                  text, a, env, envelope=e2)
        # the optional check values
        plant("semantic check value written", text, a, env,
              envelope=dataclasses.replace(env, semantic=not env.semantic))
        plant("integrity check value left out", text, a, env,
              envelope=dataclasses.replace(env, integrity=False))
        # an unknown word in place of the first known content word
        for shape, word in (("r", r_word), ("nu", nu_word)):
            t = copy.deepcopy(a.moves)
            w = first(t, lambda x: x.get("kind") == "word" and x.get("status") == "known")
            if w is not None:
                w.update(form=word, entry=None, status="unknown")
                plant("unknown word of %d symbols in place of a known one" % len(word),
                      text, a, env, trees=t)
        # a name no reference uses, on the first unnamed unit
        t = copy.deepcopy(a.moves)
        u = first(t, lambda x: x.get("kind") in UNIT_KINDS and x.get("name") is None)
        if u is not None:
            used = {x.get("name") for x in units(t[0])}
            u["name"] = min(n for n in range(NAMES) if n not in used)
            canonical(t)
            plant("name no reference uses, on the first unnamed unit", text, a, env, trees=t)

    registers_ = {c: {"precision-bound": r["precision-bound by default"],
                      "order": r["order"]} for c, r in sorted(lang.registers.items())}
    result = {
        "sample": [Path(p).name for p in sample],
        "message words": PROTOCOL_WORDS,
        "registers": registers_,
        "capacity": {
            "digit of a number, of the moves or of the time": {
                "bits per word": round(log2(10), 4),
                "registers": "all",
                "rule": "a number has any number of digits (grammar.md, numbers and names); "
                        "the normal form keeps every digit (conformance.md, "
                        "inv.numerals-exact); the time takes a decimal fraction where the "
                        "sender states one (protocol.md, communication time)"},
            "unknown word of 5 symbols opened by r": {
                "bits per word": round(log2(r_forms - r_listed), 4),
                "forms": r_forms, "listed": r_listed,
                "registers": [c for c, r in registers_.items() if not r["precision-bound"]],
                "rule": "a root has the length its opening fixes (sounds-and-words.md); an "
                        "unknown word is kept opaque and reported (grammar.md, content "
                        "words); a precision-bound move holds none"},
            "unknown word of 7 symbols opened by nu": {
                "bits per word": round(log2(nu_forms - nu_listed), 4),
                "forms": nu_forms, "listed": nu_listed,
                "registers": [c for c, r in registers_.items() if not r["precision-bound"]],
                "rule": "as above"},
            "name no reference uses": {
                "bits": "per message, from `count`: bits_english_original less "
                        "bits_orders_names_original, on the units whose name the English "
                        "does not show",
                "registers": "all",
                "rule": "any unit may be named (grammar.md, units); the normal form keeps "
                        "a name and renumbers it (normal.py, renumber)"},
            "semantic check value written or not": {"bits": 1, "registers": "all"},
            "integrity check value left out": {
                "bits": 1, "registers": "all",
                "rule": "only from a message that may go without it (writer.py, Envelope)"},
            "serial and first entry": {
                "bits": 0,
                "rule": "the serial counts the channel's messages from one, and the first "
                        "entry the sender's entries (protocol.md, the envelope)"},
        },
        "planted": {k: dict(v) for k, v in items.items()},
    }
    Path(args.out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["planted"], indent=1))


# ------------------------------------------------------------------ summary

def quartiles(xs):
    xs = sorted(xs)
    if not xs:
        return None
    q = statistics.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return {"n": len(xs), "min": round(xs[0], 3), "q1": round(q[0], 3),
            "median": round(q[1], 3), "q3": round(q[2], 3), "max": round(xs[-1], 3)}


def holds_intention(node) -> bool:
    """Whether a tree, a normal form or a list of either holds an intention."""
    if isinstance(node, dict):
        parts = node.get("parts")
        if isinstance(parts, list):
            values = [p.get("member", "") for p in parts
                      if isinstance(p, dict) and p.get("kind") == "value"]
            if any(m.startswith("g.attitudes-and-aims.kind-of-attitude") for m in values) \
                    and "intention" in {m.rsplit(".", 1)[-1] for m in values}:
                return True
        return any(holds_intention(v) for f, v in node.items()
                   if isinstance(v, (dict, list)) and not str(f).startswith("_"))
    if isinstance(node, list):
        return any(holds_intention(v) for v in node)
    return False


TIE_SAMPLE = 60             # messages with no intention whose surfaces are searched for ties
TIE_SURFACES = 30           # tied surfaces shuffled per message, at most
TIE_TRIALS = 40             # shuffles of each


def tie_one(job) -> dict:
    """The correction of one message for the orders the reader ties, and its check."""
    path, trials = job
    name, corpus = Path(path).name, Path(path).parent.name
    text = Path(path).read_text()
    a = api.parse(text)
    env = envelope_of(a)
    gen_d = holding(env.dialects)
    N, E = a.normal_text, english(text)
    rng = random.Random("%d:tie:%s:%s" % (SEED, corpus, name))
    _W, _WE, _f, _e, by_class, _m = layer_one(a, text, env, N, E)
    sums = collections.Counter()
    tied_surfaces = []
    for surface, code, out, trees in by_class.values():
        o = math.prod(orders(t) for t in trees)
        r = math.prod(renumberings(t) for t in trees)
        tau = math.prod(tied(t) for t in trees)
        so = [orders(t, strict=True) for t in trees]
        so = None if any(x is None for x in so) else math.prod(so)
        sums["orders"] += o
        sums["orders_valid"] += o // tau
        sums["orders_names"] += o * r
        sums["orders_names_valid"] += (o // tau) * r
        if so is not None:
            sums["strict_orders_names"] += so * r
            sums["strict_orders_names_valid"] += (so // tau) * r
        if tau > 1:
            tied_surfaces.append((tau, code, out))
            if o % tau or (so is not None and so % tau):
                sums["factor does not divide"] += 1
    tau_original = math.prod(tied(t) for t in a.moves)
    check = collections.Counter()
    expected = []
    chosen = rng.sample(tied_surfaces, min(TIE_SURFACES, len(tied_surfaces))) if trials else []
    for tau, code, out in chosen:
        for _ in range(trials):
            trees = copy.deepcopy(api.parse(out).moves)
            shuffle_all(trees, rng)
            rename(trees, rng)
            predicted = all(ties_hold(t) for t in trees)
            try:
                v = write_as_written(trees, env, gen_d)
            except Exception as exc:
                check["writer refused: " + type(exc).__name__] += 1
                continue
            b, diags = read(v)
            accepted = not diags and b.normal_text == N
            if diags and diags[0] != "d.checker.own-action":
                check["other diagnostic " + diags[0]] += 1
            check["%s, %s" % ("accepted" if accepted else "refused",
                              "predicted accepted" if predicted else "predicted refused")] += 1
            expected.append(1 / tau)

    def bits(n):
        return round(log2(n), 4) if n else None

    return {"message": name, "corpus": corpus,
            "tau_original": tau_original, "bits_tied_original": bits(tau_original),
            "surfaces": len(by_class), "surfaces_tied": len(tied_surfaces),
            "bits_orders": bits(sums["orders"]), "bits_orders_valid": bits(sums["orders_valid"]),
            "bits_orders_names": bits(sums["orders_names"]),
            "bits_orders_names_valid": bits(sums["orders_names_valid"]),
            "bits_strict_orders_names": bits(sums["strict_orders_names"]),
            "bits_strict_orders_names_valid": bits(sums["strict_orders_names_valid"]),
            "factor does not divide": sums["factor does not divide"],
            "check": dict(check),
            "share accepted expected": round(statistics.fmean(expected), 4) if expected else None}


def tie(args):
    """The correction for the orders the reader ties (report.md): every message whose
    normal form or moves hold an intention, with a check against the reader, and a fixed
    random sample of the other messages, searched for any tie."""
    counted = [json.loads(line) for line in Path(args.counts).read_text().splitlines()]
    counted = [r for r in counted if "skipped" not in r]
    candidates, others = [], []
    for r in counted:
        path = str(ROOT / "corpus" / r["corpus"] / r["message"])
        a = api.parse(Path(path).read_text())
        (candidates if holds_intention(a.normal) or holds_intention(a.moves)
         else others).append(path)
    sample = sorted(random.Random(SEED).sample(sorted(others), TIE_SAMPLE))
    jobs = [(p, TIE_TRIALS) for p in candidates] + [(p, 0) for p in sample]
    with multiprocessing.Pool(args.workers, initializer=_init) as pool:
        results = pool.map(tie_one, jobs, chunksize=1)
    out = {"candidates": results[:len(candidates)], "sample": results[len(candidates):]}
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    for r in results:
        print(r["message"], r["tau_original"], r["surfaces_tied"], r["bits_orders"],
              r["bits_orders_valid"], r["check"], r["share accepted expected"])


def summary(args):
    rs = [json.loads(line) for line in Path(args.counts).read_text().splitlines()]
    kept = [r for r in rs if "skipped" not in r]
    out = {"messages": len(rs), "counted": len(kept),
           "skipped": dict(collections.Counter(r["skipped"] for r in rs if "skipped" in r))}
    for r in kept:
        if r.get("bits_english_original") is not None:
            r["bits_layer_4"] = round(r["bits_english_original"]
                                      - r["bits_orders_names_original"], 4)
    layers = ("bits_writer", "bits_orders", "bits_orders_names", "bits_strict_orders_names",
              "bits_orders_names_original", "bits_english_original", "bits_layer_4")
    for group, members in [("all", kept)] + [(c, [r for r in kept if r["corpus"] == c])
                                            for c in CORPORA]:
        g = {}
        for f in layers:
            xs = [r[f] for r in members if r.get(f) is not None]
            g[f] = quartiles(xs)
            g[f + " per thousand words"] = quartiles(
                [r[f] * 1000 / r["words"] for r in members if r.get(f) is not None])
            g[f + " per thousand bytes"] = quartiles(
                [r[f] * 1000 / r["bytes"] for r in members if r.get(f) is not None])
        out[group] = g
    by_register = {}
    for code in sorted({c for r in kept for c in r["by_register"]}):
        xs = [r["by_register"][code] for r in kept if code in r["by_register"]]
        by_register[code] = {"messages": len(xs),
                             "bits_writer": quartiles([x["bits_writer"] for x in xs]),
                             "bits_orders_names": quartiles([x["bits_orders_names"]
                                                             for x in xs])}
    out["by register"] = by_register
    out["by register of the original"] = {
        code: quartiles([r["bits_orders_names"] for r in kept if r["register"] == code])
        for code in sorted({r["register"] for r in kept})}
    checks = collections.Counter()
    for r in kept:
        checks.update(r["checks"])
    ex = [r["exhaustive"] for r in kept if r["exhaustive"]]
    out["checks"] = {
        "variants": dict(checks),
        "exhaustive messages": len(ex),
        "exhaustive agreeing with the formula": sum(1 for e in ex if e["written"] == e["formula"]),
        "exhaustive disagreeing": [dict(e, message=r["message"]) for r in kept
                                   for e in [r["exhaustive"]] if e and
                                   e["written"] != e["formula"]],
        "planted defects tried": sum(1 for r in kept
                                     if r["planted_defect"].get("caught") is not None),
        "planted defects caught": sum(1 for r in kept if r["planted_defect"].get("caught")),
        "English differs among surfaces with the normal text":
            sum(r["english_differs"] for r in kept),
        "surfaces with twins": sum(r["twin_surfaces"] for r in kept),
        "messages where the strict count is unknown": sum(1 for r in kept
                                                          if r["strict_unknown"]),
        "messages with a name": sum(1 for r in kept if r["named"]),
        "messages whose strict count is lower": sum(
            1 for r in kept if r.get("bits_strict_orders_names") is not None
            and r["bits_strict_orders_names"] < r["bits_orders_names"]),
    }
    rw = collections.Counter()
    for r in kept:
        rw.update(r["rewrite"])
    out["rewrite"] = dict(rw)
    out["rewrite messages with more than one output from layers 1 to 3"] = sum(
        1 for r in kept if r["rewrite"]["layer 1 to 3 outputs"] > 1)
    out["writer failures"] = dict(sum((collections.Counter(r["writer_failures"])
                                       for r in kept), collections.Counter()))
    if args.q2:
        q = json.loads(Path(args.q2).read_text())
        budget = [PROTOCOL_WORDS - r["message_words"] for r in kept]
        out["Q2 per message"] = {
            "words left of the message's 155": quartiles(budget),
            "digits in the time, bits": quartiles([max(0, b - 1) * log2(10) for b in budget]),
            "unknown words of 7 symbols, bits": quartiles(
                [max(0, b - 1) * q["capacity"]["unknown word of 7 symbols opened by nu"]
                 ["bits per word"] for b in budget]),
            "names no reference uses, bits": quartiles(
                [r["bits_layer_4"] for r in kept if r.get("bits_layer_4") is not None]),
            "share of unnamed units whose name the English does not show": round(
                sum(r["units_named_unseen"] for r in kept)
                / max(1, sum(r["units_unnamed"] for r in kept)), 4),
        }
    if args.tie:
        out["ties"] = tie_summary(kept, json.loads(Path(args.tie).read_text()), layers)
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in ("messages", "counted", "skipped", "checks")},
                     indent=1))


def tie_summary(kept: list, ties: dict, layers: tuple) -> dict:
    """The figures with the orders the reader ties taken out (report.md), beside the
    figures as fixed in step 2, which are kept as they were."""
    by = {(t["corpus"], t["message"]): t for t in ties["candidates"]}
    agree = [t["bits_orders"] == r["bits_orders"] and
             t["bits_orders_names"] == r["bits_orders_names"]
             for r in kept for t in [by.get((r["corpus"], r["message"]))] if t]
    corrected = []
    for r in kept:
        r = dict(r)
        t = by.get((r["corpus"], r["message"]))
        if t:
            for f in ("bits_orders", "bits_orders_names", "bits_strict_orders_names"):
                if r.get(f) is not None:
                    r[f] = t[f + "_valid"]
            for f in ("bits_orders_names_original", "bits_english_original"):
                if r.get(f) is not None:
                    r[f] = round(r[f] - t["bits_tied_original"], 4)
            # layer 4 alone is unchanged: both of its terms lose the same bits
        corrected.append(r)
    g = {}
    for group, members in [("all", corrected)] + [
            (c, [r for r in corrected if r["corpus"] == c]) for c in CORPORA]:
        g[group] = {}
        for f in layers:
            g[group][f] = quartiles([r[f] for r in members if r.get(f) is not None])
            g[group][f + " per thousand words"] = quartiles(
                [r[f] * 1000 / r["words"] for r in members if r.get(f) is not None])
            g[group][f + " per thousand bytes"] = quartiles(
                [r[f] * 1000 / r["bytes"] for r in members if r.get(f) is not None])
    check = collections.Counter()
    for t in ties["candidates"]:
        check.update(t["check"])
    tied = [t for t in ties["candidates"] if t["surfaces_tied"]]

    def trials(t):
        return sum(v for k, v in t["check"].items()
                   if not k.startswith(("writer", "other")))

    accepted = sum(v for k, v in check.items() if k.startswith("accepted"))
    shuffled = sum(v for k, v in check.items() if not k.startswith(("writer", "other")))
    return {
        "messages holding an intention": len(ties["candidates"]),
        "of them with a tied surface": len(tied),
        "of them whose original surface is tied": sum(1 for t in tied
                                                      if t["tau_original"] > 1),
        "bits taken out, per tied message": {
            t["message"]: round(t["bits_orders_names"] - t["bits_orders_names_valid"], 4)
            for t in tied},
        "recomputed sums equal the count's": "%d of %d" % (sum(agree), len(agree)),
        "factor does not divide": sum(t["factor does not divide"] for t in ties["candidates"]),
        "check: shuffled variants of tied surfaces": dict(check),
        "check: share accepted": round(accepted / shuffled, 4) if shuffled else None,
        "check: share accepted expected": round(
            sum(t["share accepted expected"] * n for t in tied for n in [trials(t)]
                if t["share accepted expected"] is not None)
            / max(1, sum(trials(t) for t in tied)), 4) if tied else None,
        "sample of other messages": len(ties["sample"]),
        "sample messages with a tied surface": sum(1 for t in ties["sample"]
                                                   if t["surfaces_tied"]),
        "corrected": g,
    }


def main() -> None:
    global PROTOCOL_WORDS
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("count")
    c.add_argument("--out", required=True)
    c.add_argument("--workers", type=int, default=4)
    c.add_argument("--limit", type=int, default=0, help="a fixed random sample, for a trial")
    q = sub.add_parser("q2")
    q.add_argument("--out", required=True)
    s = sub.add_parser("summary")
    s.add_argument("--counts", required=True)
    s.add_argument("--q2")
    s.add_argument("--out", required=True)
    s.add_argument("--tie")
    t = sub.add_parser("tie")
    t.add_argument("--counts", required=True)
    t.add_argument("--out", required=True)
    t.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    maxima = json.loads((ROOT / "language" / "protocol.json").read_text())["maxima"]
    if maxima["message words"] != PROTOCOL_WORDS:
        raise SystemExit("the release's message words are %d, not %d"
                         % (maxima["message words"], PROTOCOL_WORDS))
    {"count": count, "q2": q2, "summary": summary, "tie": tie}[args.command](args)


if __name__ == "__main__":
    main()
