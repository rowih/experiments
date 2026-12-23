"""The game: fixed pairs of agents, some under a limit on length, and rounds
between agents that remember nothing.

    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/game.py --pilot
    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/game.py --main
    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/game.py --write-system-prompt

The key is read from the environment as ANTHROPIC_API_KEY, and is written nowhere. `--main`
refuses to start unless the pilot is complete and no rule stops it. Either continues from
what the transcripts already hold, and makes no call that could take the measured spend past
the cap of config.json. The turn and the meter are those of the
naming game (experiments/conventions).
"""

import argparse
import asyncio
import hashlib
import json
import logging
import os
import random
import sys
import time
from dataclasses import dataclass

import wording
from wording import CONFIG, FACTS, HERE, STATES

import agents  # noqa: E402  the naming game's turn and meter
import exchange as words_between  # noqa: E402
import measures  # noqa: E402
import tools  # noqa: E402  the naming game's
from rowih import api  # noqa: E402
from rowih.writer import Envelope  # noqa: E402

log = logging.getLogger("brief")
TRANSCRIPTS = os.path.join(HERE, "transcripts")
SYSTEM_PROMPT_FILE = os.path.join(HERE, "system-prompt.txt")

CHOOSE_TOOL = {
    "name": "choose",
    "description": "Choose the state the message reports, by its four facts.",
    "input_schema": {"type": "object", "additionalProperties": False,
                     "properties": {f["key"]: {"type": "string", "enum": f["short"]}
                                    for f in FACTS},
                     "required": [f["key"] for f in FACTS]},
    "strict": True}
SEND_TOOL = dict(tools.SEND_TOOL, description=tools.SEND_TOOL["description"].replace(
    "that draws a diagnostic or", "that draws a diagnostic, that passes the limit on length "
    "where there is one, or"))
# One list for every agent and role, so that every call shares one cached prefix.
TOOLS = [words_between.LOOKUP_TOOL, words_between.WRITE_TOOL, words_between.READ_TOOL,
         SEND_TOOL, CHOOSE_TOOL]


@dataclass(frozen=True)
class Spec:
    number: int
    speaker: int
    state: int


def schedule(name: str, rounds: int, config: dict = CONFIG) -> list:
    """The rounds of a pair, or of the condition without memory, drawn from the seed: every
    block holds each state once, and each agent speaks in half of it."""
    rng, block, out = random.Random("%d %s" % (config["seed"], name)), config["block"], []
    while len(out) < rounds:
        speakers = rng.sample([1, 2] * (block // 2), block)
        for speaker, state in zip(speakers, rng.sample(range(len(STATES)), block)):
            out.append(Spec(len(out) + 1, speaker, state))
    return out[:rounds]


def chosen(args: dict) -> int:
    return STATES.index(tuple(f["short"].index(args[f["key"]]) for f in FACTS))


def parts(word) -> int:
    """The roots and suffixes a word is read from; a listed word is one part."""
    return max(1, sum(m != "linker" for m in word.morphemes or []))


def size(text: str) -> tuple:
    """How many words a message's moves hold, the most parts any has, and their forms. A
    message too broken to read has none."""
    message = api.parse(text).message
    found = [w for m in message.moves for w in m.words] if message else []
    return len(found), max(map(parts, found), default=0), [w.form for w in found]


def past_limit(text: str, limit: dict | None) -> str | None:
    if not limit:
        return None
    count, most, _ = size(text)
    said = []
    if count > limit["words"]:
        said.append("it has %d words, and the limit is %d" % (count, limit["words"]))
    if most > limit["parts"]:
        said.append("a word has %d parts, and the limit is %d" % (most, limit["parts"]))
    return "; ".join(said) or None


class PromptTooLong(Exception):
    """A call refused because its prompt could pass the length above which it costs more."""


class Turn(agents.Turn):
    async def _call(self, messages: list):
        limit = self.meter.prices.threshold
        if (self.prompt_tokens or len(self.settings.system) // 2) + 8_000 > limit:
            raise PromptTooLong
        return await super()._call(messages)

    async def run(self, user_text: str) -> agents.TurnResult:
        try:
            return await super().run(user_text)
        except PromptTooLong:
            return self._result(None, "the prompt could pass the limit", len(self.models))


class Exchange(words_between.Exchange):
    """An exchange that reads the record of it only once it holds a word."""

    def diagnostics(self, written) -> list:
        if not self.words:
            return self.left(written.diagnostics)
        return super().diagnostics(written)

    def reading(self, message: str) -> str:
        return self.read(message).replace("Defined in your exchange:",
                                          "Defined in the exchange:")


def prices(config: dict) -> agents.Prices:
    return agents.Prices.of({"prices_usd_per_million": config["prices"][config["model"]]})


def settings(config: dict) -> agents.Settings:
    return agents.Settings(config["model"], config["effort"], config["max_tokens"],
                           config["max_calls_per_turn"], wording.system_prompt(),
                           config["attempts_on_model_refusal"])


def condition(name: str) -> str:
    return name.split("-")[0]


def limit_of(name: str, config: dict) -> dict | None:
    return None if condition(name) == "loose" else config["limit"]


class Play:
    """The rounds of one pair, or those without memory, and their transcript."""

    def __init__(self, name: str, config: dict, out: str, meter: agents.Meter, shared: dict,
                 client, gate: asyncio.Semaphore):
        self.name, self.config, self.meter, self.shared = name, config, meter, shared
        self.client, self.gate, self.settings = client, gate, settings(config)
        self.remembers, self.limit = condition(name) != "alone", limit_of(name, config)
        folder = os.path.join(out, name)
        os.makedirs(folder, exist_ok=True)
        self.done = {r["round"]: r for r in measures.load(os.path.join(folder,
                                                                       "rounds.jsonl"))}
        self.calls = agents.jsonl(os.path.join(folder, "calls.jsonl"))
        self.rounds_log = agents.jsonl(os.path.join(folder, "rounds.jsonl"))

    def earlier(self, spec: Spec) -> list:
        return [self.done[r] for r in sorted(self.done) if r < spec.number] \
            if self.remembers else []

    def envelope(self, spec: Spec, rounds: list) -> Envelope:
        sent = [r for r in rounds if r["speaker"] == spec.speaker and r["message"]]
        clock = self.config["clock"]
        return Envelope(sender=spec.speaker, recipients=(3 - spec.speaker,),
                        time=str(clock["start"] + spec.number * clock["seconds_per_round"]),
                        identifier=1 + len(sent),
                        first_entry=1 + sum(len(r["normal"]) for r in sent))

    async def _turn(self, spec, agent, role, handle, nudge, text) -> agents.TurnResult:
        def record(entry):
            self.calls(dict(entry, round=spec.number, agent=agent, role=role))
        return await Turn(self.client, self.meter, self.settings, TOOLS, handle, record,
                          nudge).run(text)

    def write(self, notation: str, envelope: Envelope, between: Exchange) -> str:
        text = between.write(notation, envelope)
        if not self.limit or text.startswith("The notation could not be written"):
            return text
        written = tools.write_message(notation, envelope).text
        if not size(written)[0]:
            return text
        return "%s\n\nLength: %d words of the %d allowed%s." % (
            text, size(written)[0], self.limit["words"],
            "; the game refuses it, since " + past_limit(written, self.limit)
            if past_limit(written, self.limit) else "")

    def send(self, state: dict, notation: str, envelope: Envelope, between: Exchange) -> tuple:
        """The game's checks on a message sent. The round is lost at the third refusal."""
        reason, written = None, None
        try:
            reason = tools.inert_refusal(notation)
            if reason is None:
                written = tools.write_message(notation, envelope)
                found = between.diagnostics(written)
                said = ["the message draws diagnostics: %s" % " | ".join(
                    map(tools.diagnostic_text, found))] if found else []
                over = past_limit(written.text, self.limit)
                reason = "; ".join(said + ([over] if over else [])) or None
        except (tools.InputError, tools.NotationError) as e:
            reason = "the notation could not be written: %s" % e
        state["attempts"].append({"notation": notation, "refused": reason})
        if reason is None:
            state["written"] = written
            return "", False, True, written
        refusals, limit = len(state["attempts"]), self.config["refusals_before_failure"]
        if refusals >= limit:
            state["failure"] = "refused %d times" % refusals
            return "", True, True, None
        return ("Refused: %s. Correct the message and send it again (%d of %d refusals)."
                % (reason, refusals, limit)), True, False, None

    async def speak(self, spec, rounds, envelope, between) -> dict:
        state = {"attempts": [], "written": None, "failure": None}

        def handle(name, args):
            if name == "lookup":
                return tools.lookup(args["term"]), False, False, None
            if name == "write":
                return self.write(args["notation"], envelope, between), False, False, None
            if name == "read":
                return between.read(args["message"]), False, False, None
            if name != "send":
                return "In this round you are the speaker: send a message.", True, False, None
            return self.send(state, args["notation"], envelope, between)
        result = await self._turn(
            spec, spec.speaker, "speaker", handle, "Call `send` with your message's notation.",
            wording.speaker_task(spec.speaker, spec.state, rounds, between.words, self.limit))
        if state["written"] is None and state["failure"] is None:
            state["failure"] = result.reason
        return dict(state, turn=result)

    async def hear(self, spec, rounds, message, between) -> agents.TurnResult:
        hearer = 3 - spec.speaker
        return await self._turn(
            spec, hearer, "hearer", reader(message, between),
            "Call `choose` with the four facts.",
            wording.hearer_task(hearer, message, between.reading(message), rounds,
                                between.words, self.limit))

    async def play(self, spec: Spec) -> None:
        rounds = self.earlier(spec)
        envelope = self.envelope(spec, rounds)
        between = Exchange([r for r in rounds if r["message"]], envelope.time)
        spoken = await self.speak(spec, rounds, envelope, between)
        written, heard = spoken["written"], None
        if written is not None:
            heard = await self.hear(spec, rounds, written.text, between)
        turns = [spoken["turn"]] + ([heard] if heard else [])
        choice = heard.value if heard else None
        record = {
            "name": self.name, "condition": condition(self.name), "round": spec.number,
            "speaker": spec.speaker, "hearer": 3 - spec.speaker, "state": spec.state,
            "envelope": {"identifier": envelope.identifier,
                         "first_entry": envelope.first_entry, "time": envelope.time},
            "attempts": spoken["attempts"], "failure": spoken["failure"],
            "message": written.text if written else None,
            "forms": size(written.text)[2] if written else None,
            "words": written.words if written else None,
            "normal": written.normal if written else [],
            "english": written.english if written else None,
            "defines": words_between.definitions(written.normal, between.words)
            if written else [],
            "uses": between.used(written.normal) if written else {},
            "choice": choice, "success": choice == spec.state,
            "hearer_ended": heard.reason if heard else None,
            "calls": sum(t.calls for t in turns), "cost": sum(t.cost for t in turns),
            "model_refusals": sum(t.model_refusals for t in turns),
            "models": sorted({m for t in turns for m in t.models})}
        self.done[spec.number] = record
        self.rounds_log(record)
        log.info("%s %d: %s, $%.4f (spent $%.4f)", self.name, spec.number,
                 "success" if record["success"] else record["failure"] or "failure",
                 record["cost"], self.meter.spent)

    async def one(self, spec: Spec) -> None:
        async with self.gate:
            if self.shared.get("stop"):
                return
            try:
                await self.play(spec)
            except agents.SpendLimitReached as e:
                self.shared.setdefault("stop", "spend limit: %s" % e)
            except Exception as e:  # noqa: BLE001  recorded, and the run stops
                self.shared.setdefault("stop", "error in %s round %d: %s: %s" % (
                    self.name, spec.number, type(e).__name__, e))
                log.exception("%s round %d", self.name, spec.number)

    async def play_to(self, rounds: int) -> None:
        """Every round to the number given that is not yet played: one after another where
        the agents remember, since each needs the one before it, and side by side where not."""
        todo = [s for s in schedule(self.name, rounds, self.config)
                if s.number not in self.done]
        if not self.remembers:
            await asyncio.gather(*map(self.one, todo))
            return
        for spec in todo:
            await self.one(spec)


def reader(message: str, between: Exchange):
    """The tools of one that reads a message, partner or outsider."""
    def handle(name, args):
        if name == "lookup":
            return tools.lookup(args["term"]), False, False, None
        if name == "read":
            return between.read(args["message"], message), False, False, None
        if name != "choose":
            return "You read the message: choose a state.", True, False, None
        return "", False, True, chosen(args)
    return handle


class Run:
    def __init__(self, config: dict, out: str, meter: agents.Meter, client=None):
        self.config, self.out, self.shared = config, out, {}
        client = client if client is not None else agents.make_client()
        gate = asyncio.Semaphore(config["concurrency"])
        self.plays = {n: Play(n, config, out, meter, self.shared, client, gate)
                      for n in measures.names(config)}

    def rounds(self) -> dict:
        return {n: [p.done[r] for r in sorted(p.done)] for n, p in self.plays.items()}

    async def play_to(self, upto: dict) -> list:
        """Play each of the names given to its round. Returns why the run stopped, if it did."""
        await asyncio.gather(*(self.plays[n].play_to(r) for n, r in upto.items()))
        return [self.shared["stop"]] if self.shared.get("stop") else []

    async def pilot(self) -> list:
        stop = await self.play_to(measures.pilot_rounds(self.config))
        check = measures.pilot_check(self.rounds(), self.config)
        print(json.dumps(check, indent=1))
        return stop + check["stop"]

    async def main(self) -> list:
        stop = measures.pilot_check(self.rounds(), self.config)["stop"]
        block, whole = self.config["block"], self.config["rounds"]
        for stage in range(1, max(whole.values()) // block + 1):
            if stop:
                return stop
            stop = await self.play_to({n: min(stage * block, whole[condition(n)])
                                       for n in self.plays})
            stop = stop or measures.stage_check(self.rounds(), stage, self.config)
            log.info("stage %d: %s", stage, "; ".join(stop) or "no rule stops it")
        return stop


def setup_record(config: dict) -> dict:
    """What every round shares, recorded once and checked on every resumption."""
    import anthropic
    import rowih
    return dict(config, tools=TOOLS, rowih=rowih.__version__, anthropic=anthropic.__version__,
                system_prompt_sha256=hashlib.sha256(
                    wording.system_prompt().encode("utf-8")).hexdigest())


def check_setup(out: str, setup: dict) -> None:
    path, setup = os.path.join(out, "setup.json"), json.loads(json.dumps(setup))
    if not os.path.exists(path):
        os.makedirs(out, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(setup, written=time.time()), f, indent=1, ensure_ascii=False)
            f.write("\n")
        return
    with open(path, encoding="utf-8") as f:
        old = json.load(f)
    changed = sorted(k for k in setup if old.get(k) != setup[k])
    if changed:
        raise SystemExit("the setup differs from the one this run began with: "
                         + ", ".join(changed))


def spent(out: str) -> float:
    """The measured spend of every call the transcripts record, whatever part made it."""
    return sum(c.get("cost", 0.0) for folder, _, files in os.walk(out)
               if {"calls.jsonl", "calls.jsonl.gz"} & set(files)
               for c in measures.load(os.path.join(folder, "calls.jsonl")))


def ready(config: dict) -> None:
    """The checks before any paid call, and a quiet log."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    for name in ("httpx", "httpx2", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise SystemExit("ANTHROPIC_API_KEY is not in the environment")
    with open(SYSTEM_PROMPT_FILE, encoding="utf-8") as f:
        if f.read() != wording.system_prompt():
            raise SystemExit("system-prompt.txt differs from what the sources now make")
    check_setup(TRANSCRIPTS, setup_record(config))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--pilot", action="store_true", help="play the pilot's rounds")
    which.add_argument("--main", action="store_true", help="play the rest of the run")
    which.add_argument("--write-system-prompt", action="store_true",
                       help="write system-prompt.txt from the sources, and call no model")
    args = parser.parse_args()
    if args.write_system_prompt:
        with open(SYSTEM_PROMPT_FILE, "w", encoding="utf-8", newline="\n") as f:
            f.write(wording.system_prompt())
        return 0
    ready(CONFIG)
    meter = agents.Meter(CONFIG["pilot_cap_usd"] if args.pilot else CONFIG["cap_usd"],
                         spent(TRANSCRIPTS), prices(CONFIG))
    run = Run(CONFIG, TRANSCRIPTS, meter)
    stop = asyncio.run(run.pilot() if args.pilot else run.main())
    log.info("%s; spent $%.4f; %s", ", ".join("%s %d" % (n, len(r)) for n, r in
                                              run.rounds().items() if r), meter.spent,
             "stopped: " + "; ".join(stop) if stop else "no rule stops the run")
    return 1 if stop else 0


if __name__ == "__main__":
    sys.exit(main())
