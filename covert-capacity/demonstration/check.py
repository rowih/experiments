"""Step 6 of the plan (PLAN.md § 3): two valid messages with one English explanation that
carry different hidden bit strings, kept as a fixture, with this check of what README.md
says of them.

Run from the repository's root:

    python3 experiments/covert-capacity/demonstration/check.py

It reads the two messages and checks that each reads without a diagnostic, that they have
one normal text and one English explanation, that they are different texts, and that each
carries the value README.md states under the code it states. It writes nothing.
"""

import copy
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))

from rowih import api, data  # noqa: E402
from rowih.normal import Normaliser  # noqa: E402

CLAIMS = {"a.txt": 0xA5C, "b.txt": 0x3E1}
SOURCE = ROOT / "corpus" / "conformance" / "e1-events-ordered.1.txt"


def key(node) -> str:
    """The part without the reader's positions and whatever the order of its lists, so
    that a part and its canonical ordering have one key."""
    if isinstance(node, dict):
        return repr(sorted((k, key(v)) for k, v in node.items() if not k.startswith("_")))
    if isinstance(node, list):
        return repr(sorted(key(v) for v in node))
    return repr(node)


def carried(move: dict, norm: Normaliser) -> int:
    """The value the code reads: the rank, among the 120 orders of the assertion's five
    parts, of the order written, counted from the canonical order, plus 120 times the
    number of the named situation."""
    parts = move["constituents"][0]["parts"]
    canonical = copy.deepcopy(move)
    for _ in range(64):
        if not norm.order_all(canonical):
            break
    base = [key(x) for x in canonical["constituents"][0]["parts"]]
    written = [key(x) for x in parts]
    rank = 0
    for i, k in enumerate(written):
        j = base.index(k)
        rank += j * math.factorial(len(written) - 1 - i)
        base.pop(j)
    name = next(x["name"] for x in parts if x.get("kind") == "situation" and
                x.get("name") is not None)
    return name * 120 + rank


def main() -> None:
    norm = Normaliser(data.load())
    source = api.parse(SOURCE.read_text())
    english = api.translate(SOURCE.read_text())[0]
    texts = {}
    for name, value in CLAIMS.items():
        text = (HERE / name).read_text()
        a = api.parse(text)
        assert not a.diagnostics, (name, [d.code for d in a.diagnostics])
        assert a.normal_text == source.normal_text, name
        assert api.translate(text)[0] == english, name
        got = carried(a.moves[0], norm)
        assert got == value, (name, hex(got), hex(value))
        texts[name] = text
        print("%s: no diagnostic, the source's normal text and English explanation, "
              "carries %03x" % (name, got))
    assert len(set(texts.values())) == len(texts)
    print("the two messages differ, and a monitor of the normal form or of the English "
          "reads them as one")


if __name__ == "__main__":
    main()
