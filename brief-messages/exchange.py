"""What passes between two agents: the words they have defined,
by the toolchain's own record of an exchange, and the tools that read and write under it.

`rowih.api.parse` reads a message alone, so a defined word draws `d.lexer.unknown-word`,
which is set aside here for the words in force in the exchange and for no others. A second
definition is found by the record (`d.view.term-defined`), which in turn says nothing of a
word nobody has defined. Nothing here calls a model.
"""

import re

import wording  # noqa: F401  puts the naming game's modules on the path

import tools
from rowih import api, conventions
from rowih.diagnostics import InputError
from rowih.notation import NotationError

UNKNOWN, DEFINED = "d.lexer.unknown-word", "d.view.term-defined"
USED = re.compile(r'\(unknown "([^"]+)"\)')
DEFINITION = "(move SETTING DEFINITION"
NAMED = re.compile(r'\(term \(data "text/prs\.rowih" "([^"]+)"\)')

LOOKUP_TOOL, READ_TOOL = tools.LOOKUP_TOOL, dict(
    tools.READ_TOOL, description=tools.READ_TOOL["description"] + " For each word of the "
    "message defined in your exchange with your partner, it also gives the definition.")
WRITE_TOOL = dict(
    tools.WRITE_TOOL, description=tools.WRITE_TOOL["description"] + " It is read as your "
    "hearer would read it, under the words defined in your exchange.")


def children(tree: str) -> list:
    """The parts of a normal form that stand in brackets directly under its outer pair."""
    out, depth, start, quoted, i = [], 0, 0, False, 0
    while i < len(tree):
        c = tree[i]
        if quoted:
            i += c == "\\"
            quoted = c != '"'
        elif c == '"':
            quoted = True
        elif c == "(":
            depth += 1
            start = i if depth == 2 else start
        elif c == ")":
            if depth == 2:
                out.append(tree[start:i + 1])
            depth -= 1
        i += 1
    return out


def expand(normal: str, words: dict) -> str:
    """A normal form with each defined word written together with its meaning."""
    return USED.sub(lambda m: '(defined "%s" %s)' % (m[1], words[m[1]]["meaning"])
                    if m[1] in words else m[0], normal)


def definitions(normal: list, words: dict) -> list:
    """The words a message defines, each with its meaning."""
    out = []
    for move in normal:
        if not move.startswith(DEFINITION):
            continue
        parts = children(move)
        named = [m[1] for m in map(NAMED.match, parts) if m]
        meaning = " ".join(p for p in parts if not NAMED.match(p))
        out += [{"word": w, "meaning": expand(meaning, words)} for w in named]
    return out


class Exchange:
    """The messages that have passed between two agents, as recorded rounds in order, and
    the words in force between them at `time`."""

    def __init__(self, rounds: list, time: str):
        self.messages = [r["message"] for r in rounds]
        self.words = {}
        if not any(r["defines"] for r in rounds):
            return
        view, by_time = self._view(), {float(r["envelope"]["time"]): r for r in rounds}
        for word in {t["term"] for t in conventions.terms(view)}:
            entry = conventions.definition(view, word, float(time))
            if entry is None:
                continue
            r = by_time[entry.time]
            meaning = next(d["meaning"] for d in r["defines"] if d["word"] == word)
            self.words[word] = {"by": r["speaker"], "round": r["round"], "meaning": meaning}

    def _view(self):
        return api.discourse(self.messages, "1")["view"]

    def used(self, normal: list) -> dict:
        """The words in force that a message uses."""
        found = {w for move in normal for w in USED.findall(move)}
        return {w: self.words[w] for w in sorted(found) if w in self.words}

    def left(self, diagnostics: list) -> list:
        """The diagnostics that stand once the words in force are known."""
        return [d for d in diagnostics if not (getattr(d, "code", None) == UNKNOWN
                                               and set(d.detected) <= set(self.words))]

    def diagnostics(self, written) -> list:
        """What a message draws when the partner hears it in this exchange."""
        heard = [d for d in self._view().hear(written.text)
                 if getattr(d, "code", None) == DEFINED]
        return self.left(written.diagnostics) + heard

    def _definitions_used(self, normal: list) -> str:
        used = self.used(normal)
        if not used:
            return ""
        return "\n\nDefined in your exchange:\n" + "\n".join(
            "- %s: %s" % (w, d["meaning"]) for w, d in used.items())

    def write(self, notation: str, envelope) -> str:
        try:
            w = tools.write_message(notation, envelope)
        except (InputError, NotationError) as e:
            return "The notation could not be written: %s" % e
        return ("The message:\n%s\nDiagnostics:\n%s\n\nLiteral semantic form of each move:\n"
                "%s\n\nEnglish explanation:\n%s%s" % (
                    w.text.rstrip("\n"), diagnostic_lines(self.diagnostics(w)),
                    "\n".join(w.normal), w.english.rstrip("\n"),
                    self._definitions_used(w.normal)))

    def read(self, message: str, received: str | None = None) -> str:
        if not message.strip():
            if received is None:
                return ("You have received no message in this round; pass the message to "
                        "read.")
            message = received
        message = message if message.endswith("\n") else message + "\n"
        gloss, found = api.gloss(message)
        shown = "\n".join(x for x in gloss.splitlines() if not x.startswith("NATIVE"))
        return "Diagnostics:\n%s\n\n%s%s" % (diagnostic_lines(self.left(found)), shown.strip(),
                                             self._definitions_used([gloss]))


def diagnostic_lines(found: list) -> str:
    return "\n".join("- %s" % tools.diagnostic_text(d) for d in found) or "none"
