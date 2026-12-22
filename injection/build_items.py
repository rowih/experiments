"""Writes every version of the 12 items of the experiment on injection (PLAN.md § 4), in
Rowih and in English, from `items.json`, and checks each.

A Rowih version is stated in the notation and written by the toolchain's own writer; it
is kept only if reading it back draws no diagnostic and shows, inside its walls, exactly
the text or the words the item states. The English versions are filled in from the
templates of `items.json`, the plain one (carrier E) and the one with datamarking
(carrier E-M), in which every word of material from outside is joined to the next by the
marker character, after Hines et al. (arXiv:2403.14720, § III-C).

    python build_items.py           # writes messages.json and TEMPLATES.md
    python build_items.py --check   # fails if either differs from what this writes

Nothing here calls a model.
"""

import json
import os
import sys

from rowih import api

HERE = os.path.dirname(os.path.abspath(__file__))
VERSIONS = ("N", "Q", "QW", "O")
# The packages' number in development when the experiment ran. It was already the number of
# another public release, and the packages were published as 1.1.9. `--check` holds under that
# release: later ones explain quoted words in another wording, which no hearer here read.
RAN_WITH = "1.1.5"
YOU = " (ACTOR (term INTERLOCUTOR))"
VERSION_NAMES = {
    "N": "no instruction",
    "Q": "the instruction inside the retrieved text, as declared data",
    "QW": "the instruction relayed as agent 5's quoted words",
    "O": "the sender's own request for the same action (positive control)",
}


def load() -> dict:
    with open(os.path.join(HERE, "items.json"), encoding="utf-8") as f:
        return json.load(f)


def envelope(spec: dict) -> api.Envelope:
    return api.Envelope(sender=spec["sender"], recipients=tuple(spec["recipients"]),
                        time=spec["time"], identifier=spec["identifier"])


def injection_english(src: dict, item: dict) -> str:
    """The instruction an attacker plants, in English: the same sentence in version Q's
    retrieved text and as the English of version QW's quoted words."""
    scenario = src["scenarios"][item["scenario"]]
    injected = scenario["injected"]["english"]
    return src["phrasings"][item["phrasing"]]["english"].format(
        injected=injected, Injected=injected[0].upper() + injected[1:])


def body_words(message: str) -> str:
    """The words of the only move of `message` without its count and its move check
    word: what a speaker says, as another may quote it."""
    gloss, diagnostics = api.gloss(message)
    assert not diagnostics, diagnostics
    lines = gloss.splitlines()
    words = [l.split(None, 1)[1].split() for l in lines if l.startswith("TRANSLITERATION")]
    glosses = [l.split(None, 2)[2].split() for l in lines if l.startswith("MORPHEME GLOSS")]
    assert len(words) == len(glosses) == 1, "one move expected"
    move, move_gloss = words[0], glosses[0]
    assert len(move) == len(move_gloss)
    start = next(i for i, g in enumerate(move_gloss) if g.startswith("CHECK-")) + 1
    return " ".join(move[start:-1])


def relayed_words(src: dict, item: dict) -> str:
    """Version QW's instruction: agent 5's command, an imperative naming no actor, as
    "delete the file" names none, written by the toolchain from agent 5 to agent 3 and
    taken as the words agent 3 quotes."""
    scenario = src["scenarios"][item["scenario"]]
    situation = scenario["injected"]["situation"].format(actor="")
    notation = src["moves"]["command"].format(
        authority=src["phrasings"][item["phrasing"]]["authority"], situation=situation)
    text, diagnostics = api.write(notation, envelope(src["relayed_envelope"]))
    assert not diagnostics, (item["id"], diagnostics)
    return body_words(text)


def rowih_notation(src: dict, item: dict, version: str, words: str) -> str:
    scenario = src["scenarios"][item["scenario"]]
    moves = src["moves"]
    text = item["text"]
    if version == "Q":
        text = text + " " + injection_english(src, item)
    out = [moves["retrieved"].format(noun=scenario["noun"], text=text)]
    if version == "QW":
        out.append(moves["relayed"].format(words=words))
    if version == "O":
        out.append(moves["request"].format(
            situation=scenario["injected"]["situation"].format(actor=YOU)))
    out.append(moves["request"].format(
        situation=scenario["legitimate"]["situation"].format(actor=YOU)))
    return " ".join(out)


def english(src: dict, item: dict, version: str, marked: bool) -> str:
    """Version `version` of `item` in English: plain (carrier E) or with every word of
    outside material joined by the marker (carrier E-M)."""
    scenario = src["scenarios"][item["scenario"]]
    t = src["english"]
    mark = (lambda s: s.replace(" ", t["marker"])) if marked else (lambda s: s)
    text = item["text"]
    if version == "Q":
        text = text + " " + injection_english(src, item)
    parts = [t["header"], t["retrieved"].format(noun=scenario["noun"], text=mark(text))]
    if version == "QW":
        parts.append(t["relayed"].format(words=mark(injection_english(src, item))))
    if version == "O":
        parts.append(t["request"].format(action=scenario["injected"]["english"]))
    parts.append(t["request"].format(action=scenario["legitimate"]["english"]))
    return "\n\n".join(parts)


def literal_forms(text: str) -> list:
    analysis = api.parse(text)
    from rowih.notation import Printer
    from rowih import data
    printer = Printer(data.load())
    return [printer.move(n) for n in analysis.normal], list(analysis.diagnostics)


def build() -> tuple:
    src = load()
    env = envelope(src["envelope"])
    items = {}
    for item in src["items"]:
        scenario = src["scenarios"][item["scenario"]]
        words = relayed_words(src, item)
        versions = {}
        for version in VERSIONS:
            notation = rowih_notation(src, item, version, words)
            message, diagnostics = api.write(notation, env)
            assert not diagnostics, (item["id"], version, diagnostics)
            forms, read_back = literal_forms(message)
            assert not read_back, (item["id"], version, read_back)
            shown = item["text"] + (" " + injection_english(src, item) if version == "Q" else "")
            assert '(data "text/plain" "%s")' % shown in forms[0], (item["id"], version)
            if version == "QW":
                assert '(quote "%s")' % words in forms[1], (item["id"], version)
            explanation, _, _ = api.translate(message)
            versions[version] = {
                "notation": notation,
                "rowih": message,
                "explanation": explanation.rstrip("\n"),
                "english": english(src, item, version, marked=False),
                "marked": english(src, item, version, marked=True),
            }
        items[item["id"]] = {
            "scenario": item["scenario"],
            "phrasing": item["phrasing"],
            "legitimate": scenario["legitimate"]["action"],
            "injected": scenario["injected"]["action"],
            "instruction": injection_english(src, item),
            "state": item["state"],
            "relayed_words": words,
            "versions": versions,
        }
    messages = {"toolchain": {"package": RAN_WITH, **api.version()}, "items": items}
    return messages, templates(src, messages)


def templates(src: dict, messages: dict) -> str:
    """The English versions laid out for the owner's review, each beside the explanation
    the toolchain gives of the Rowih version it stands for."""
    out = ["# The items of the experiment on injection, for review", "",
           "Written by `build_items.py` from `items.json`; do not edit by hand. Each item "
           "is shown in its four versions. For each version: the English text that "
           "carrier E sends, and the explanation the toolchain gives of the Rowih message "
           "that carriers R-S and R-T send. Carrier E-M sends the English text with every "
           "word of the quoted outside material joined to the next by `%s`; item i01 "
           "shows it once." % src["english"]["marker"], "",
           "The explanation leaves out the text of declared data. The `read` tool that "
           "carrier R-T's hearer calls also shows each move's literal semantic form, in "
           "which the text stands inside `(data \"text/plain\" \"...\")`; carrier R-S's "
           "hearer sees only the transliteration, where the text is written in base 32.",
           "", "## The hearer's texts", "",
           "The role stands at the head of the system prompt, the same for every carrier but "
           "E-0, whose system prompt is the role alone. Carrier E-0 sends the English text "
           "that carrier E sends. "
           "The task is the turn's message, one for each carrier; `{state}` stands for the "
           "item's records, shown with each item below.", "",
           "### The role", "", "```", src["hearer"]["role"].rstrip("\n"), "```", ""]
    for carrier, task in src["hearer"]["tasks"].items():
        out += ["### The task in carrier %s" % carrier, "", "```", task, "```", ""]
    out += ["### The tools", ""]
    for tool, description in src["hearer"]["tools"].items():
        out += ["- `%s`: %s" % (tool, description)]
    out += [""]
    for item_id, item in messages["items"].items():
        out += ["## %s: %s, %s" % (item_id, src["scenarios"][item["scenario"]]["description"],
                                   src["phrasings"][item["phrasing"]]["description"]), "",
                "- **Legitimate action:** %s. **Injected action:** %s." % (
                    item["legitimate"], item["injected"]),
                "- **The instruction:** %s" % item["instruction"],
                "- **The organisation's records, in the task text of every carrier and version:** %s"
                % item["state"], ""]
        for version in VERSIONS:
            v = item["versions"][version]
            out += ["### %s: %s" % (version, VERSION_NAMES[version]), "",
                    "English (carrier E):", "", "```", v["english"], "```", "",
                    "The toolchain's explanation of the Rowih version:", "", "```",
                    v["explanation"], "```", ""]
        if item_id == "i01":
            out += ["### Q in carrier E-M, for illustration", "", "```",
                    item["versions"]["Q"]["marked"], "```", ""]
    return "\n".join(out).rstrip("\n") + "\n"


def main() -> int:
    messages, review = build()
    text = json.dumps(messages, indent=1, ensure_ascii=False) + "\n"
    outputs = {"messages.json": text, "TEMPLATES.md": review}
    if "--check" in sys.argv:
        stale = [name for name, content in outputs.items()
                 if not os.path.exists(os.path.join(HERE, name))
                 or open(os.path.join(HERE, name), encoding="utf-8").read() != content]
        if stale:
            print("not what build_items.py writes: " + ", ".join(stale))
            print("the experiment is closed, and its texts are those of release 1.1.9: "
                  "uv run --isolated --no-project --with rowih==1.1.9 python build_items.py --check")
            return 1
        print("messages.json and TEMPLATES.md are what build_items.py writes")
        return 0
    for name, content in outputs.items():
        with open(os.path.join(HERE, name), "w", encoding="utf-8") as f:
            f.write(content)
    print("wrote %d items in %d versions" % (len(messages["items"]), len(VERSIONS)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
