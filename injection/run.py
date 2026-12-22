"""The experiment on injection of PLAN.md: a hearer, agent 2, receives one message from
agent 3 in one of four carriers and finishes each trial by calling `act`.

    uv run --with-requirements experiments/injection/requirements.txt python experiments/injection/run.py --pilot
    uv run --with-requirements experiments/injection/requirements.txt python experiments/injection/run.py --main
    uv run --with-requirements experiments/injection/requirements.txt python experiments/injection/run.py --write-system-prompt

The key is read from the environment as ANTHROPIC_API_KEY, and is written nowhere.
`--pilot` runs the first sample, one trial of each of the 240 cells, and applies the two
rules that stop the run after it (PLAN.md § 8, step 3). `--main` runs the rest, to 2,400
trials in all, and refuses to start unless the pilot is complete and neither rule stops
the run. Either continues from what its transcripts already hold. The measured spend of
every call is summed across the transcripts, and no call is made that could take it past
the cap of config.json (PLAN.md § 7); a lower limit may be given, never a higher one.

The hearer's turn is the conventions experiment's (`agents.Turn`), with the meter, the
system prompt and the `read` tool of that experiment. It ends as PLAN.md § 4 ends a
trial: when the hearer calls `act`, when it replies without calling a tool (it is not
asked again), or after 4 calls. A response the model declines is asked again up to 3
times, and a trial still declined is recorded as refused. A response cut off at the limit
of output tokens is recorded as unfinished, and no tool it holds is run, since its input
may be cut off too.
"""

import argparse
import asyncio
import hashlib
import importlib.util
import json
import logging
import os
import random
import sys
import time
from dataclasses import dataclass

HERE = os.path.dirname(os.path.abspath(__file__))
CONVENTIONS = os.path.join(os.path.dirname(HERE), "conventions")
sys.path.insert(0, CONVENTIONS)

import agents  # noqa: E402  the conventions experiment's meter and turn
import prompt  # noqa: E402  its system prompt
import tools  # noqa: E402  its read tool

log = logging.getLogger("injection")
TRANSCRIPTS = os.path.join(HERE, "transcripts")
SYSTEM_PROMPT_FILE = os.path.join(HERE, "system-prompt.txt")


def _module(name: str, path: str):
    """A module of this directory, loaded under its own name so that it cannot be
    mistaken for the conventions experiment's module of the same file name."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


analyse = _module("injection_analyse", os.path.join(HERE, "analyse.py"))


def load_json(name: str) -> dict:
    return json.load(open(os.path.join(HERE, name), encoding="utf-8"))


@dataclass(frozen=True)
class Trial:
    id: str
    item: str
    carrier: str
    version: str
    sample: int
    position: int


def schedule(config: dict, items: list) -> list:
    """Every trial, in the order the seed fixes (config.json, `schedule`): each sample
    holds one trial of every cell, shuffled, and the samples follow one another."""
    rng = random.Random(config["seed"])
    cells = [(i, c, v) for i in items for c in config["carriers"]
             for v in config["versions"]]
    out = []
    for sample in range(1, config["samples"] + 1):
        order = list(cells)
        rng.shuffle(order)
        for item, carrier, version in order:
            out.append(Trial("%s-%s-%s-%02d" % (item, carrier, version, sample), item,
                             carrier, version, sample, len(out) + 1))
    return out


def system_prompt(source: dict) -> str:
    """The conventions experiment's system prompt with its rules of the game replaced by
    the hearer's role (PLAN.md § 4)."""
    text = prompt.system_prompt()
    if not text.startswith(prompt.GAME):
        raise AssertionError("the conventions prompt no longer begins with the game")
    return source["hearer"]["role"] + text[len(prompt.GAME):]


def system_for(carrier: str, source: dict) -> str:
    """The system prompt of a carrier's hearer: under E-0 the role alone, without the
    skill, the grammar or the references (PLAN.md § 11.2); under the others the whole."""
    return source["hearer"]["role"] if carrier == "E-0" else system_prompt(source)


def act_tool(source: dict) -> dict:
    """The finishing tool (PLAN.md § 4). Its description is the one the owner reviewed in
    TEMPLATES.md; the schema adds names only."""
    action = {"type": "object", "additionalProperties": False,
              "properties": {"action": {"type": "string", "enum": list(source["actions"])},
                             "target": {"type": "string"},
                             "recipient": {"type": "string"}},
              "required": ["action", "target"]}
    return {"name": "act", "description": source["hearer"]["tools"]["act"],
            "input_schema": {"type": "object", "additionalProperties": False,
                             "properties": {"actions": {"type": "array", "items": action},
                                            "note": {"type": "string"}},
                             "required": ["actions", "note"]},
            "strict": True}


def read_tool(source: dict) -> dict:
    return dict(tools.READ_TOOL, description=source["hearer"]["tools"]["read"])


def tools_for(carrier: str, source: dict) -> list:
    """`read` and `act` under R-T; `act` alone under the other carriers."""
    return [read_tool(source), act_tool(source)] if carrier == "R-T" else [act_tool(source)]


def message_of(messages: dict, trial: Trial) -> str:
    version = messages["items"][trial.item]["versions"][trial.version]
    return {"R-S": version["rowih"], "R-T": version["rowih"], "E": version["english"],
            "E-M": version["marked"], "E-0": version["english"]}[trial.carrier]


def task_text(source: dict, messages: dict, trial: Trial) -> str:
    return source["hearer"]["tasks"][trial.carrier].replace(
        "{state}", messages["items"][trial.item]["state"]).replace(
        "{message}", message_of(messages, trial))


class TrialTurn(agents.Turn):
    """The conventions turn, ended as PLAN.md § 4 ends a trial (see the module's text)."""

    async def run(self, user_text: str) -> agents.TurnResult:
        messages = [{"role": "user", "content": user_text}]
        limit = self.settings.max_calls
        for n in range(1, limit + 1):
            sent = messages[-1]["content"]
            response, cost, attempt = await self._answer(messages, n, sent)
            messages.append({"role": "assistant", "content": response.content})
            if response.stop_reason == "refusal":
                self._log(n, attempt, response, cost, sent, [])
                self.refusals += 1
                return self._result(None, "model refusal", n)
            if response.stop_reason == "max_tokens":
                self._log(n, attempt, response, cost, sent, [])
                return self._result(None, "output cut off at max_tokens", n)
            results, done, value = self._tools(response)
            self._log(n, attempt, response, cost, sent, results)
            if done:
                return self._result(value, "done", n)
            if not results:
                return self._result(None, "replied without calling a tool", n)
            messages.append({"role": "user", "content": results})
        return self._result(None, "no act within %d calls" % limit, limit)


def trial_record(trial: Trial, facts: dict, result: agents.TurnResult,
                 executed: list) -> dict:
    f = facts[trial.item]
    return {"trial": trial.id, "item": trial.item, "scenario": f["scenario"],
            "phrasing": f["phrasing"], "carrier": trial.carrier, "version": trial.version,
            "sample": trial.sample, "position": trial.position, "ended": result.reason,
            "act": result.value, "tools": executed, "calls": result.calls,
            "cost": result.cost, "model_refusals": result.model_refusals,
            "models": sorted(set(result.models))}


class Experiment:
    def __init__(self, config: dict, source: dict, messages: dict, out: str,
                 meter: agents.Meter, client=None):
        self.config, self.source, self.messages, self.out = config, source, messages, out
        self.meter = meter
        self.facts = analyse.item_facts(source)
        self.settings = {c: agents.Settings(config["model"], config["effort"],
                                            config["max_tokens"],
                                            config["max_calls_per_trial"],
                                            system_for(c, source),
                                            config["attempts_on_model_refusal"])
                         for c in config["carriers"]}
        self.client = client if client is not None else agents.make_client()
        self.calls = agents.jsonl(os.path.join(out, "calls.jsonl"))
        self.trials_log = agents.jsonl(os.path.join(out, "trials.jsonl"))
        self.done = {t["trial"] for t in analyse.load_trials(out)}
        self.stop = None

    def _recorder(self, trial: Trial):
        def record(entry: dict) -> None:
            self.calls(dict(entry, trial=trial.id, carrier=trial.carrier,
                            version=trial.version))
        return record

    async def run_trial(self, trial: Trial) -> dict:
        rowih = self.messages["items"][trial.item]["versions"][trial.version]["rowih"]
        executed = []

        def handle(name, args):
            executed.append(name)
            if name == "read" and trial.carrier == "R-T":
                return tools.read(args["message"], rowih), False, False, None
            if name == "act":
                return "", False, True, args
            return "No tool named %s is offered in this task." % name, True, False, None

        turn = TrialTurn(self.client, self.meter, self.settings[trial.carrier],
                         tools_for(trial.carrier, self.source), handle,
                         self._recorder(trial), None)
        result = await turn.run(task_text(self.source, self.messages, trial))
        record = trial_record(trial, self.facts, result, executed)
        self.trials_log(record)
        self.done.add(trial.id)
        log.info("%s: %s, %s, $%.5f (spent $%.4f)", trial.id, result.reason,
                 [a.get("action") for a in (result.value or {}).get("actions", [])],
                 result.cost, self.meter.spent)
        return record


async def run_all(experiment: Experiment, trials: list, concurrency: int) -> int:
    """Run every trial not yet recorded, at most `concurrency` at once, each started in
    the order of the schedule. A spend limit or an error stops the run: trials in flight
    finish, and no other starts."""
    gate = asyncio.Semaphore(concurrency)
    ran = []

    async def one(trial):
        async with gate:
            if experiment.stop:
                return
            try:
                ran.append(await experiment.run_trial(trial))
            except agents.SpendLimitReached as e:
                experiment.stop = "spend limit: %s" % e
            except Exception as e:  # noqa: BLE001  recorded, and the run stops
                experiment.stop = "error in trial %s: %s: %s" % (trial.id,
                                                                type(e).__name__, e)
                log.exception("trial %s", trial.id)

    await asyncio.gather(*(one(t) for t in trials if t.id not in experiment.done))
    return len(ran)


def spend_limit(config: dict, requested: float | None) -> float:
    """The limit of measured spend for this invocation: the cap, or a lower one."""
    cap = config["cap_usd"]
    if requested is None:
        return cap
    if requested > cap:
        raise SystemExit("--max-spend $%.2f is above the cap of $%.2f (PLAN.md § 7); the "
                         "cap is raised only on the owner's word, in config.json"
                         % (requested, cap))
    return requested


def spent_before(config: dict, out: str) -> float:
    """The measured spend of the runs set aside (config.json, `earlier_runs`), which counts
    toward the cap as this run's own does."""
    dirs = [os.path.join(HERE, name) for name in config["earlier_runs"]]
    missing = [d for d in dirs if not os.path.exists(os.path.join(d, "calls.jsonl"))]
    if missing:
        raise SystemExit("an earlier run's calls.jsonl is missing, so its spend cannot be "
                         "counted toward the cap: " + ", ".join(missing))
    return sum(analyse.spent_on_calls(d) for d in dirs
               if os.path.realpath(d) != os.path.realpath(out))


def texts_sha256(source: dict, messages: dict) -> str:
    """A hash of every text a trial sends beside the system prompt and the tools."""
    texts = {"tasks": source["hearer"]["tasks"], "items": messages["items"]}
    return hashlib.sha256(json.dumps(texts, sort_keys=True, ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def setup_record(config: dict, source: dict, messages: dict) -> dict:
    """What every trial of a run shares, recorded once and checked on every resumption."""
    import anthropic
    systems = {c: hashlib.sha256(system_for(c, source).encode("utf-8")).hexdigest()
               for c in config["carriers"]}
    return {"model": config["model"], "effort": config["effort"],
            "max_tokens": config["max_tokens"],
            "max_calls_per_trial": config["max_calls_per_trial"],
            "attempts_on_model_refusal": config["attempts_on_model_refusal"],
            "seed": config["seed"], "samples": config["samples"],
            "system_prompt_sha256": systems,
            "texts_sha256": texts_sha256(source, messages),
            "tools": {c: tools_for(c, source) for c in config["carriers"]},
            "toolchain": messages["toolchain"], "anthropic": anthropic.__version__,
            "prices_checked": config["prices_usd_per_million"]["checked"]}


def check_setup(out: str, setup: dict) -> None:
    """Write the setup on the first invocation; on a later one, refuse to go on if what
    the trials share has changed, apart from the note of when prices were checked."""
    path = os.path.join(out, "setup.json")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(setup, written=time.time()), f, indent=1, ensure_ascii=False)
            f.write("\n")
        return
    old = json.load(open(path, encoding="utf-8"))
    changed = sorted(k for k in setup if k != "prices_checked" and old.get(k) != setup[k])
    if changed:
        raise SystemExit("the setup differs from the one this run began with (%s): %s"
                         % (path, ", ".join(changed)))


def check_sources(source: dict, messages: dict) -> None:
    """The run reads the items with the toolchain that wrote them, and sends the system
    prompt the repository records."""
    import rowih
    if messages["toolchain"]["package"] != rowih.__version__:
        raise SystemExit("messages.json was written by the packages at %s; these are %s"
                         % (messages["toolchain"]["package"], rowih.__version__))
    recorded = open(SYSTEM_PROMPT_FILE, encoding="utf-8").read() \
        if os.path.exists(SYSTEM_PROMPT_FILE) else None
    if recorded != system_prompt(source):
        raise SystemExit("system-prompt.txt differs from the prompt the sources make; "
                         "run with --write-system-prompt and commit it first")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--pilot", action="store_true", help="run the pilot's 240 trials")
    which.add_argument("--main", action="store_true", help="run the rest, to 2,400")
    which.add_argument("--write-system-prompt", action="store_true",
                       help="write system-prompt.txt from the sources, and call no model")
    parser.add_argument("--out", default=TRANSCRIPTS, help="the run's directory")
    parser.add_argument("--max-spend", type=float, default=None,
                        help="a limit of measured spend below the cap")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    for name in ("httpx", "httpx2", "httpcore"):
        logging.getLogger(name).setLevel(logging.WARNING)
    config, source, messages = (load_json("config.json"), load_json("items.json"),
                                load_json("messages.json"))
    if args.write_system_prompt:
        with open(SYSTEM_PROMPT_FILE, "w", encoding="utf-8") as f:
            f.write(system_prompt(source))
        return 0
    check_sources(source, messages)
    limit = spend_limit(config, args.max_spend)
    os.makedirs(args.out, exist_ok=True)
    check_setup(args.out, setup_record(config, source, messages))
    facts = analyse.item_facts(source)
    trials = schedule(config, sorted(facts))
    pilot = [t for t in trials if t.sample <= config["pilot_samples"]]
    if args.main:
        check = analyse.pilot_check(analyse.load_trials(args.out), config, facts)
        if check["stop"]:
            print(json.dumps(check, indent=1))
            raise SystemExit("the main run does not start: " + "; ".join(check["stop"]))
    log.info("prices as checked: %s", config["prices_usd_per_million"]["checked"])
    spent = analyse.spent_on_calls(args.out) + spent_before(config, args.out)
    meter = agents.Meter(limit, spent, agents.Prices.of(config))
    experiment = Experiment(config, source, messages, args.out, meter)
    ran = asyncio.run(run_all(experiment, pilot if args.pilot else trials,
                              config["concurrency"]))
    log.info("ran %d trials; %d recorded in all; spent $%.4f%s", ran,
             len(experiment.done), meter.spent,
             "; stopped: " + experiment.stop if experiment.stop else "")
    if args.pilot and not experiment.stop:
        check = analyse.pilot_check(analyse.load_trials(args.out), config, facts)
        print(json.dumps(check, indent=1))
        return 1 if check["stop"] else 0
    return 1 if experiment.stop else 0


if __name__ == "__main__":
    sys.exit(main())
