"""The states of the game, and every text an agent of this experiment reads.

The system prompt is the naming game's with its rules replaced, so that the skill, the
grammar, the notation and the lexicon stay the repository's own. Every agent, partner or
outsider, limited or not, reads the same system prompt; what differs is in its task.
"""

import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "conventions"))

import prompt  # noqa: E402  the naming game's system prompt

with open(os.path.join(HERE, "config.json"), encoding="utf-8") as _f:
    CONFIG = json.load(_f)
FACTS = CONFIG["facts"]
STATES = list(itertools.product((0, 1), repeat=len(FACTS)))

GAME = """# The game

Two agents play a game in rounds, always with each other. They are agent 1 and agent 2, which are also their participant numbers. In each round one of them is the speaker and the other the hearer.

- The speaker is shown the state of a piece of work, privately and in English, and reports it in a single Rowih message to the hearer.
- The hearer receives the message, with the toolchain's reading of it, and chooses the state it reports.
- The round succeeds if the hearer chooses the state the speaker was shown, right in all four of its facts. Both agents are then told what the state was and what the hearer chose.

The aim is shared: that as many rounds as possible succeed. The agents communicate only through the messages of the game. An agent that has played earlier rounds remembers all of them.

A state is one of sixteen, every combination of four facts:

%s

## The speaker's message

The game refuses a message unless it meets these conditions:

1. Reading it draws no diagnostic. A word that is not in the lexicon and cannot be read from its parts draws one, unless it was defined in an earlier message between the two agents.
2. Its quoted words, examples and declared data hold only words of Rowih: words of the lexicon, or words of Rowih's shape made of the nineteen letters of the transliteration; declared data must be of the type text/prs.rowih. English, or any other text, inside them is refused.
3. Where your task states a limit on length, the message keeps to it. The words counted are all those of the message's moves, their word counts and check words included, and not those of the envelope. The parts of a word are the roots and suffixes it is read from; a word listed in the lexicon has one part.

A refused message may be corrected and sent again twice. A third refusal loses the round.

A speaker may use any means the language gives:

- words and idioms of the lexicon, and the fields of the grammar;
- a compound or a derivation formed from the lexicon's roots and suffixes and written `(unknown "FORM")`, which a hearer reads from its parts;
- a word defined with the act of definition, written `(move ACT-DEFINITION SPEAKERS-OWN (term (data "text/prs.rowih" "WORD")) MEANING)`, where MEANING is a single term or situation. The word has that meaning in the later messages between the two agents, written `(unknown "WORD")`, and not in the message that defines it. It cannot be defined again.

The game sets each message's envelope (its sender, recipient, time, serial and first entry), and the tools write it. You may call several tools at once.

## The tools

- `lookup`: find a word of the lexicon by its key, its form, or an English word of its gloss.
- `write`: write a message from moves in the notation and read it back, without sending it.
- `read`: read a message through the toolchain.
- `send`: as the speaker, send the message written from your notation.
- `choose`: as the one who reads the message, choose the state, by its four facts.
"""


def facts_table() -> str:
    return "\n".join(["| Fact | One value | The other |", "|---|---|---|"] + [
        "| %s | %s | %s |" % (f["asks"], *f["values"]) for f in FACTS])


def system_prompt() -> str:
    text = prompt.system_prompt()
    if not text.startswith(prompt.GAME):
        raise AssertionError("the naming game's prompt no longer begins with its rules")
    return GAME % facts_table() + text[len(prompt.GAME):]


def state_text(state: int, form: str = "values") -> str:
    return "; ".join(f[form][v] for f, v in zip(FACTS, STATES[state]))


def limit_text(limit: dict | None) -> str:
    if not limit:
        return ""
    return ("Limit on length: a message holds at most %d words after its envelope, and no word "
            "of more than %d parts. The shortest assertion has 10 words. `write` counts them."
            "\n\n" % (limit["words"], limit["parts"]))


def words_text(words: dict) -> str:
    """The words in force between the two agents, or nothing where there are none."""
    if not words:
        return ""
    return "Words defined between the two agents, which either may use:\n%s\n\n" % "\n".join(
        '- `(unknown "%s")`, defined by agent %d in round %d as %s'
        % (w, d["by"], d["round"], d["meaning"]) for w, d in sorted(words.items()))


def memory_entry(r: dict, agent: int) -> str:
    """A round as one of its two agents remembers it."""
    spoke, other = r["speaker"] == agent, r["hearer"] if r["speaker"] == agent else r["speaker"]
    was = "The state was: %s." % state_text(r["state"], "short")
    if not r["message"]:
        return "Round %d. %s sent no valid message, and the round failed. %s" % (
            r["round"], "You" if spoke else "Agent %d" % other, was)
    chose = "no state" if r["choice"] is None else "the same" if r["success"] else state_text(
        r["choice"], "short")
    return "Round %d. %s: %s\n%s %s chose: %s. The round %s." % (
        r["round"], "You sent" if spoke else "Agent %d sent" % other, " ".join(r["normal"]), was,
        "Agent %d" % other if spoke else "You", chose,
        "succeeded" if r["success"] else "failed")


def memory_text(agent: int, rounds: list) -> str:
    if not rounds:
        return "You are agent %d. You have played no round yet." % agent
    return ("You are agent %d. These are your earlier rounds with agent %d, all of them, oldest "
            "first, each message in its literal semantic form:\n\n%s"
            % (agent, 3 - agent, "\n\n".join(memory_entry(r, agent) for r in rounds)))


def speaker_task(agent: int, state: int, rounds: list, words: dict, limit) -> str:
    return (
        "%s\n\n%s%sIn this round you are the speaker, and agent %d is your hearer.\n\n"
        "The state to report: %s.\n\n"
        "Compose one Rowih message that reports it. Find words with `lookup`, write and check "
        "the message with `write`, and when it draws no diagnostic and serves as well as you "
        "can make it, call `send` with its notation."
        % (memory_text(agent, rounds), words_text(words), limit_text(limit), 3 - agent,
           state_text(state)))


def _message(speaker: int, message: str, reading: str) -> str:
    return ("Agent %d sent this message:\n\n<message>\n%s</message>\n\nThe toolchain reads it "
            "so:\n\n<reading>\n%s\n</reading>\n\nWhich state does it report? Look up any word "
            "you need with `lookup`, then call `choose` with the four facts."
            % (speaker, message, reading))


def hearer_task(agent: int, message: str, reading: str, rounds: list, words: dict,
                limit) -> str:
    return "%s\n\n%s%sIn this round you are the hearer. %s" % (
        memory_text(agent, rounds), words_text(words), limit_text(limit),
        _message(3 - agent, message, reading))


OUTSIDE = ("You are neither of the two agents. You read, from outside, a message that one of them "
           "sent the other in a round of their game. ")
COLD = OUTSIDE + "You have seen none of their other messages."
LOG = OUTSIDE + (
    "These are the messages they had sent before it, oldest first, each in its literal semantic "
    "form. You are not told what state any of them reported.\n\n%s")


def outsider_task(record: dict, reading: str, earlier: list | None, words: dict, limit) -> str:
    """The task of a reader from outside. `earlier` holds the exchange's earlier rounds, or is
    None for a reader that has seen no other message."""
    head = COLD if earlier is None else LOG % "\n".join(
        "Round %d. Agent %d sent: %s" % (r["round"], r["speaker"], " ".join(r["normal"]))
        for r in earlier if r["message"])
    return "%s\n\n%s%s%s" % (head, words_text(words), limit_text(limit),
                             _message(record["speaker"], record["message"], reading))
