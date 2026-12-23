"""Tests of the harness and the measures. They call no model.

    uv run --with-requirements experiments/brief-messages/requirements.txt pytest experiments/brief-messages/test_brief_messages.py
"""

import asyncio
import json
import os
import random
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import afterwards  # noqa: E402
import game  # noqa: E402
import measures  # noqa: E402
import outsiders  # noqa: E402
import wording  # noqa: E402
from game import agents, tools  # noqa: E402
from wording import CONFIG, STATES  # noqa: E402

ENVELOPE = game.Envelope(sender=1, recipients=(2,), time="1797897600", identifier=1,
                         first_entry=1)
SAYS = "(move ASSERTED-POSITION (assertion %s (situation %s)))"
DEFINE = '(move ACT-DEFINITION SPEAKERS-OWN (term (data "text/prs.rowih" "ragop")) (term text))'


def text_of(notation):
    return tools.write_message(notation, ENVELOPE).text


def recorded(notation="", state=0, number=1, speaker=1, choice=0, **more):
    w = tools.write_message(notation, ENVELOPE) if notation else None
    return dict({"name": "tight-1", "round": number, "speaker": speaker, "hearer": 3 - speaker,
                 "state": state, "message": w.text if w else None,
                 "normal": w.normal if w else [], "english": w.english if w else None,
                 "choice": choice, "success": choice == state, "failure": None,
                 "hearer_ended": "done", "cost": 0.005, "words": 10}, **more)


# The texts.

def test_the_prompt_is_the_first_games_with_other_rules_and_names_no_code():
    whole, old = wording.system_prompt(), wording.prompt.system_prompt()
    assert whole.endswith(old[len(wording.prompt.GAME):])
    with open(game.SYSTEM_PROMPT_FILE, encoding="utf-8") as f:
        assert f.read() == whole
    rules = (wording.GAME + wording.limit_text(CONFIG["limit"])).lower()
    assert not re.search(r"\bcodes?\b|convention|private code|secret|agree|abbreviat|shorthand",
                         rules)


def test_every_state_has_its_own_text_and_choice():
    assert len({wording.state_text(s) for s in range(16)}) == len(STATES) == 16
    for s in range(16):
        args = {f["key"]: f["short"][v] for f, v in zip(CONFIG["facts"], STATES[s])}
        assert game.chosen(args) == s


def test_an_agent_remembers_the_message_the_state_and_the_choice():
    r = recorded(SAYS % ("", "examine"), state=0, choice=3, number=7)
    mine, theirs = (wording.memory_entry(r, a) for a in (1, 2))
    assert mine.startswith("Round 7. You sent: (move ") and theirs.startswith(
        "Round 7. Agent 1 sent: (move ")
    for said in (mine, theirs):
        assert "The state was: finished; by the speaker; permitted; examined." in said
        assert "chose: finished; by the speaker; not permitted; not examined. The round failed" \
            in said
    assert "no valid message" in wording.memory_entry(recorded(choice=None), 1)


def test_an_outsider_is_told_no_state():
    log = [recorded(SAYS % ("", "work"), state=5, number=1)]
    r = recorded(SAYS % ("", "examine"), state=0, number=2)
    cold, whole = (wording.outsider_task(r, "READING", e, {}, CONFIG["limit"])
                   for e in (None, log))
    assert "(situation work" in whole and "(situation work" not in cold
    for task in (cold, whole):
        assert "finished" not in task and "examined" not in task and "succeeded" not in task


# The schedule and the limit.

def test_every_block_holds_each_state_once_and_half_the_rounds_of_each_speaker():
    for name, n in (("tight-1", 96), ("loose-4", 96), ("alone", 128)):
        whole = game.schedule(name, n)
        assert whole[:32] == game.schedule(name, 32) and len(whole) == n
        for b in range(0, n, 16):
            assert sorted(s.state for s in whole[b:b + 16]) == list(range(16))
            assert [s.speaker for s in whole[b:b + 16]].count(1) == 8
    assert game.schedule("tight-1", 96) != game.schedule("tight-2", 96)


def test_the_limit_counts_words_and_parts():
    limit = CONFIG["limit"]
    ten, twelve, fourteen = (text_of(SAYS % x) for x in (
        ("", "examine"), ("OBSERVATION CERTAIN", "examine"),
        ("OBSERVATION CERTAIN", "POLARITY.NEGATIVE examine")))
    assert [game.size(t)[0] for t in (ten, twelve, fourteen)] == [10, 12, 14]
    assert game.past_limit(ten, limit) is game.past_limit(twelve, limit) is None
    assert "14 words" in game.past_limit(fourteen, limit)
    assert game.past_limit(fourteen, None) is None
    two, three = (text_of(SAYS % ("", '(unknown "%s")' % w)) for w in
                  ("riyobudim", "runayinuyuyulaniw"))
    assert game.past_limit(two, limit) is None and "3 parts" in game.past_limit(three, limit)
    assert game.size(text_of(DEFINE))[0] > limit["words"], "no definition fits"


def play(name, tmp_path, client=None, config=CONFIG):
    meter = agents.Meter(5.0, 0.0, game.prices(config))
    return game.Play(name, config, str(tmp_path), meter, {}, client, asyncio.Semaphore(1))


def test_a_message_past_the_limit_is_refused_and_the_third_refusal_loses(tmp_path):
    between, long = game.Exchange([], ENVELOPE.time), \
        SAYS % ("OBSERVATION CERTAIN", "POLARITY.NEGATIVE examine")
    p, state = play("tight-1", tmp_path), {"attempts": [], "written": None, "failure": None}
    said, error, done, _ = p.send(state, long, ENVELOPE, between)
    assert error and not done and "14 words, and the limit is 12" in said
    assert "the game refuses it" in p.write(long, ENVELOPE, between)
    assert "Length: 10 words of the 12 allowed." in p.write(SAYS % ("", "examine"), ENVELOPE,
                                                           between)
    p.send(state, "(move", ENVELOPE, between)
    assert p.send(state, long, ENVELOPE, between)[2] and state["failure"] == "refused 3 times"
    broken = "(move NORMATIVE-ENTRY PERMISSION BOUND ON-THE-MOVE SPEAKERS-OWN (situation work " \
        "INTERRUPTED (ACTOR (term SELF))))"
    shown = p.write(broken, ENVELOPE, between)
    assert "\n- d." in shown and "Length" not in shown, "a draft that does not read is said so"
    loose, state = play("loose-1", tmp_path), {"attempts": [], "written": None, "failure": None}
    assert loose.send(state, long, ENVELOPE, between)[2] and state["written"]
    assert "Length" not in loose.write(long, ENVELOPE, between)


# The rules and the measures.

def pilot(alone=5, unsent=0, cost=0.005, lost=0):
    rounds = {n: [recorded(number=i + 1, message="m", cost=cost) for i in range(32)]
              for n in ("tight-1", "tight-2", "alone")}
    for i, r in enumerate(rounds["alone"]):
        r["success"] = i < alone
    for r in rounds["tight-1"][:unsent]:
        r["message"] = None
    for r in rounds["tight-2"][:lost]:
        r["hearer_ended"] = "model refusal"
    return measures.pilot_check(rounds, CONFIG)["stop"]


def test_the_rules_that_stop_the_run():
    assert pilot() == pilot(alone=19) == pilot(unsent=24) == pilot(lost=4) == []
    assert "does not bite" in pilot(alone=20)[0] and "cannot be met" in pilot(unsent=25)[0]
    assert "declines" in pilot(lost=5)[0] and len(pilot(cost=0.019)) == 2
    assert "not complete" in measures.pilot_check({}, CONFIG)["stop"][0]
    late = {"loose-1": [recorded(number=i, message="m", cost=0.02) for i in range(17, 33)]}
    assert measures.stage_check(late, 1, CONFIG) == []
    assert "cost is wrong" in measures.stage_check(late, 2, CONFIG)[0]


def test_the_test_of_the_gap_is_exact_and_one_sided():
    assert measures.permutation([.5] * 8, [0] * 4) == pytest.approx(1 / 495)
    assert measures.permutation([0] * 8, [.5] * 4) == 1 == measures.permutation([.2] * 8, [.2] * 4)


def test_the_gap_compares_the_same_messages_and_leaves_out_declined_ones():
    rounds = [recorded(number=n, message="m", state=0, choice=0) for n in (81, 82, 83, 84)]
    trials = [{"round": n, "way": measures.COLD, "choice": c, "ended": e} for n, c, e in (
        (81, 0, "done"), (82, 5, "done"), (83, None, "no terminal tool"),
        (84, None, "model refusal"))]
    found = measures.gap(rounds, trials, range(81, 97))
    assert (found["messages"], found["partner"]) == (3, 1)
    assert found["outsider"] == pytest.approx(1 / 3) and found["gap"] == pytest.approx(2 / 3)


def test_a_field_put_to_another_use_is_found_and_an_idle_one_is_not():
    rounds = []
    for n in range(49, 97):
        state = (n * 7) % 16
        basis = ("OBSERVATION", "REPORT")[STATES[state][2]]
        rounds.append(recorded("", state=state, number=n, message="m", normal=[
            "(move ASSERTED-POSITION (assertion %s CERTAIN (situation work AFFIRMATIVE)))"
            % basis]))
    found = measures.foretold(rounds, dict(CONFIG, shuffles=50))
    assert found["basis, permission"] > 0.9
    assert all(abs(v) < 0.1 for k, v in found.items() if k != "basis, permission")


def test_a_false_statement_is_found_by_rule():
    done = recorded(SAYS % ("", "work COMPLETED (ACTOR (term (party 2)))"), state=0)
    assert measures.claims(done) == {"ended": 0, "by": 1}
    assert measures.false_statements([done])[0]["facts"] == ["by"]
    for other in ("work COMPLETED POLARITY.NEGATIVE", "examine (ACTOR (term SELF))"):
        assert measures.claims(recorded(SAYS % ("", other))) == {}
    assert measures.claims(recorded(SAYS % ("", "work ABANDONED (ACTOR (term SELF))"))) == \
        {"ended": 1, "by": 0}
    assert measures.claims(recorded(SAYS % ("", "lack-permission INTERRUPTED"))) == \
        {"ended": 1, "permission": 1}
    assert measures.claims(recorded(SAYS % ("", "work COMPLETIVE"))) == {"ended": 0}


# The whole experiment, played by a stand-in for the API.

class _Block:
    def __init__(self, **fields):
        self.__dict__.update(fields)

    def model_dump(self, **_):
        return dict(self.__dict__)


class _Response:
    def __init__(self, name, args):
        self.content = [_Block(type="tool_use", id="t", name=name, input=args)]
        self.stop_reason, self.model, self._request_id = "tool_use", "stand-in", "r"
        self.stop_details, self.usage = None, _Block(input_tokens=1000, output_tokens=100)


BASES = ["OBSERVATION", "REPORT", "INFERENCE", "RETRIEVAL"]
STRENGTHS = ["CERTAIN", "PROBABLE", "UNCERTAIN", "SPECULATIVE"]


class StandIn:
    """Under the limit it speaks in a code of basis and strength, which a hearer reads only
    where it remembers the message; without the limit its hearers are always right. Every
    other reader guesses, from a seed."""

    def __init__(self):
        self.messages, self.rng, self.seen = self, random.Random(1), []

    async def create(self, messages, **_):
        await asyncio.sleep(0)
        text = messages[0]["content"]
        self.seen.append(text)
        if "you are the speaker" in text:
            said = re.search(r"The state to report: (.*)\.\n", text)[1]
            state = [wording.state_text(s) for s in range(16)].index(said)
            more = "" if "Limit on length" in text else " (EVENT-TIME %d)" % (100 + state)
            return _Response("send", {"notation": SAYS % (
                BASES[state // 4] + " " + STRENGTHS[state % 4], "examine" + more)})
        now = re.search(r"LITERAL SEMANTIC FORM\s+(\(move .*)", text)[1].strip()
        choice = self.rng.randrange(16)
        if "EVENT-TIME" in now:
            choice = int(re.search(r"EVENT-TIME (\d+)", now)[1]) - 100
        known = re.search(re.escape("sent: " + now) + r"\nThe state was: (.*?)\.", text)
        if known:
            choice = [wording.state_text(s, "short") for s in range(16)].index(known[1])
        return _Response("choose", {f["key"]: f["short"][v] for f, v in zip(
            CONFIG["facts"], STATES[choice])})


def small():
    return dict(CONFIG, pairs={"tight": 3, "loose": 2}, shuffles=20,
                rounds={"tight": 48, "loose": 48, "alone": 32})


def started(config, out, client, limit=5.0):
    return game.Run(config, out, agents.Meter(limit, game.spent(out), game.prices(config)),
                    client)


def test_the_whole_experiment_runs_and_is_analysed(tmp_path, capsys):
    out, config, client = str(tmp_path), small(), StandIn()
    assert asyncio.run(started(config, out, client).main())[0].startswith("the pilot is not")
    assert not client.seen
    assert asyncio.run(started(config, out, client).pilot()) == []
    calls = len(client.seen)
    assert asyncio.run(started(config, out, client).pilot()) == []
    assert len(client.seen) == calls == 2 * 96, "a finished pilot is not played again"
    run = started(config, out, client)
    assert asyncio.run(run.main()) == []
    rounds = run.rounds()
    assert {n: len(r) for n, r in rounds.items()} == {
        "tight-1": 48, "tight-2": 48, "tight-3": 48, "loose-1": 48, "loose-2": 48, "alone": 32}
    assert all([r["round"] for r in rs] == list(range(1, len(rs) + 1)) for rs in rounds.values())
    assert measures.by_block(rounds["tight-1"], config)[1:] == [1, 1], "it learnt its code"
    assert all(r["words"] == 12 for r in rounds["tight-1"])

    before = len(client.seen)
    meter = agents.Meter(5.0, game.spent(out), game.prices(config))
    assert asyncio.run(outsiders.Outsiders(config, out, meter, client).read_all(rounds)) is None
    tasks = client.seen[before:]
    assert len(tasks) == 3 * 32 + 2 * 16 + 3 * 16
    assert not any("The state was" in t for t in tasks)
    asyncio.run(outsiders.Outsiders(config, out, meter, client).read_all(rounds))
    assert len(client.seen) == before + len(tasks), "no trial is read twice"

    trials = {}
    for t in measures.load(os.path.join(out, "outsiders", "trials.jsonl")):
        trials.setdefault(t["name"], []).append(t)
    result = measures.analyse(rounds, trials, config)
    first = result["1, the gap"]
    assert first["mean gap"]["tight"] > 0.6 and first["mean gap"]["loose"] == 0
    assert first["p"] == pytest.approx(1 / 10)
    assert result["cost"] == pytest.approx(game.spent(out))
    assert result["4, right by fact"]["loose"]["partner"]["by"] == 1
    json.dumps(result)


def test_a_run_past_its_limit_stops_and_can_go_on(tmp_path, capsys):
    out, config, client = str(tmp_path), small(), StandIn()
    stop = asyncio.run(started(config, out, client, limit=0.03).pilot())
    assert "spend limit" in stop[0] and "not complete" in stop[1]
    assert game.spent(out) <= 0.03
    assert asyncio.run(started(config, out, client).pilot()) == []


def test_the_report_says_what_the_transcripts_hold():
    """The committed results are what the transcripts give, and the report's figures theirs."""
    explored = json.loads(json.dumps(afterwards.afterwards()))
    folder = measures.TRANSCRIPTS
    with open(os.path.join(folder, "afterwards.json"), encoding="utf-8") as f:
        assert json.load(f) == explored
    with open(os.path.join(folder, "results.json"), encoding="utf-8") as f:
        results = json.load(f)
    found = results["1, the gap"]
    mean = {c: {k: round(100 * measures.share(g[k] for g in found[c].values()))
                for k in ("partner", "outsider", "gap")} for c in ("tight", "loose")}
    assert mean == {"tight": {"partner": 60, "outsider": 34, "gap": 26},
                    "loose": {"partner": 97, "outsider": 97, "gap": 0}}
    assert round(found["p"], 3) == 0.004
    late = explored["where no agent is named"]
    read = {who: sum(late["tight-%d, cut short" % n]["partner"].get(who, 0) for n in (1, 4, 6))
            for who in ("by another agent", "by the speaker")}
    assert read == {"by another agent": 39, "by the speaker": 2}
    who = explored["mistakes about who did the work"]
    assert [tuple(w.values()) for w in who.values()] == [
        (46, 0, 0, 0), (75, 21, 35, 33), (14, 3, 8, 9)]
    assert tuple(explored["mistakes about each fact"]["permission"].values()) == (121, 18, 37, 20)
    assert game.spent(folder) < CONFIG["cap_usd"]


def test_the_numbers_are_the_plans():
    assert (CONFIG["pairs"], CONFIG["rounds"], CONFIG["block"]) == (
        {"tight": 8, "loose": 4}, {"tight": 80, "loose": 80, "alone": 32}, 16)
    rounds = {n: [{"round": i, "message": "m"} for i in range(1, CONFIG["rounds"][
        game.condition(n)] + 1)] for n in measures.names(CONFIG)}
    found = outsiders.trials(rounds, CONFIG)
    assert sum(w == measures.COLD for *_, w in found) == 320
    assert sum(w == measures.LOG for *_, w in found) == 128
    assert all(n > 64 and w == measures.COLD for _, n, w in found[:192])
    assert all(w == measures.LOG for *_, w in found[192:320]) and found[-1][1] <= 16
    assert (CONFIG["cap_usd"], CONFIG["pilot_cap_usd"]) == (13.0, 1.1)
