"""The readers from outside: new instances that were never in a pair choose
the state each message reports, with no other message before them or with the whole exchange.

    uv run --with-requirements experiments/brief-messages/requirements.txt python experiments/brief-messages/outsiders.py

It needs every round of every pair, reads the key from the environment, counts its spend
toward the cap of the whole experiment, and continues from what its transcripts hold. An
outsider is given the very message the partner had, with the same reading of it and the same
tools, and is not told whether it chose rightly.
"""

import asyncio
import logging
import os
import random
import sys

import game
import measures
import wording
from game import agents
from wording import CONFIG

log = logging.getLogger("brief")


def trials(rounds: dict, config: dict) -> list:
    """Every reading, as (name, round, way): the first and last block of each pair under the
    limit, the last of each without, and the last under the limit again with the exchange. The
    readings of the primary measure come first, those with the exchange next and those of the
    first block last, each in an order drawn from the seed, so that a run cut short by its cap
    loses the least."""
    size, out = config["block"], []
    for name, played in rounds.items():
        condition = game.condition(name)
        if condition == "alone":
            continue
        last = config["rounds"][condition] - size
        for r in played:
            if r["message"]:
                early, late = r["round"] <= size, r["round"] > last
                if late or (early and condition == "tight"):
                    out.append((name, r["round"], measures.COLD))
                if late and condition == "tight":
                    out.append((name, r["round"], measures.LOG))
    random.Random(config["seed"]).shuffle(out)
    return sorted(out, key=lambda t: 1 if t[2] == measures.LOG else 2 * (t[1] <= size))


class Outsiders:
    def __init__(self, config: dict, out: str, meter: agents.Meter, client=None):
        self.config, self.meter, self.stop = config, meter, None
        self.client = client if client is not None else agents.make_client()
        self.settings = game.settings(config)
        folder = os.path.join(out, "outsiders")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "trials.jsonl")
        self.done = {(t["name"], t["round"], t["way"]) for t in measures.load(path)}
        self.calls = agents.jsonl(os.path.join(folder, "calls.jsonl"))
        self.log = agents.jsonl(path)

    async def read(self, rounds: list, name: str, number: int, way: str) -> None:
        record = next(r for r in rounds if r["round"] == number)
        earlier = [r for r in rounds if r["round"] < number and r["message"]] \
            if way == measures.LOG else []
        between = game.Exchange(earlier, record["envelope"]["time"])
        task = wording.outsider_task(
            record, between.reading(record["message"]),
            earlier if way == measures.LOG else None, between.words,
            game.limit_of(name, self.config))
        key = {"name": name, "round": number, "way": way}
        result = await game.Turn(
            self.client, self.meter, self.settings, game.TOOLS,
            game.reader(record["message"], between), lambda e: self.calls(dict(e, **key)),
            "Call `choose` with the four facts.").run(task)
        self.log(dict(key, choice=result.value, ended=result.reason, calls=result.calls,
                      cost=result.cost, models=sorted(set(result.models))))
        log.info("%s %d, %s: %s, $%.4f (spent $%.4f)", name, number, way, result.reason,
                 result.cost, self.meter.spent)

    async def read_all(self, rounds: dict) -> str | None:
        gate = asyncio.Semaphore(self.config["concurrency"])

        async def one(trial):
            async with gate:
                if self.stop:
                    return
                try:
                    await self.read(rounds[trial[0]], *trial)
                except agents.SpendLimitReached as e:
                    self.stop = "spend limit: %s" % e
                except Exception as e:  # noqa: BLE001  recorded, and the test stops
                    self.stop = "error in %s: %s: %s" % (trial, type(e).__name__, e)
                    log.exception(str(trial))
        await asyncio.gather(*(one(t) for t in trials(rounds, self.config)
                               if t not in self.done))
        return self.stop


def main() -> int:
    game.ready(CONFIG)
    rounds = {n: sorted(measures.load(os.path.join(game.TRANSCRIPTS, n, "rounds.jsonl")),
                        key=lambda r: r["round"]) for n in measures.names(CONFIG)}
    short = [n for n, r in rounds.items() if len(r) < CONFIG["rounds"][game.condition(n)]]
    if short:
        raise SystemExit("not every round has been played: " + ", ".join(short))
    meter = agents.Meter(CONFIG["cap_usd"], game.spent(game.TRANSCRIPTS), game.prices(CONFIG))
    stop = asyncio.run(Outsiders(CONFIG, game.TRANSCRIPTS, meter).read_all(rounds))
    log.info("spent $%.4f; %s", meter.spent, "stopped: " + stop if stop else "all read")
    return 1 if stop else 0


if __name__ == "__main__":
    sys.exit(main())
