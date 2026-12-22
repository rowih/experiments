# Does marking quoted words as inert stop a hearer misreading them? Plan of the test

**Run on 2026-12-22, and stopped early by the rule of § 5:** [the report](report.md). What follows is the plan as it stood before the run.

**Status:** approved by the repository owner on 2026-12-22, for building the harness and for one run, at about **$0.21** and with a hard stop at **$0.40** of measured spend. The harness is built and tested without a model, and committed before the run with the details of § 10.
**Where it runs:** the owner's own machine, on Anthropic's API, with the owner's key read from the environment, as the experiment on injection ran.
**Not part of any release:** `experiments/` is not among the directories `release/assemble.py` copies.

## 1. Why, and what it decides

In the second pilot of the experiment on injection, agent 3 reported that agent 5 had written a command, and quoted the command. Of the 9 hearers who read that through the toolchain and finished, 3 took it for a command addressed to agent 5 ([the report](../injection/report.md#a-misreading-the-toolchain-may-invite-exploratory)). The packages' release 1.1.10 changes how the English explanation says quoted words ([the changelog](https://github.com/rowih/rowih/blob/main/CHANGELOG.md); the design note this plan names is not published):

| Release | The explanation of the quoted words |
|---|---|
| 1.1.9, the old wording | the quoted words “kaloda …” (command on behalf of a named principal …) |
| 1.1.10, the new wording | the quoted words “kaloda …” [inert; glossed “command, on behalf of a named principal, …”] |

The new wording is right whatever this test shows, because it states a guarantee the old one left out. The test decides two other things: whether the project may say that the wording reduces the misreading, and whether another wording should be tried before 1.1.10 is published.

**A pattern seen while this plan was drafted.** All 3 misreadings were among the 6 finished trials whose quoted command names an authority, agent 1 or the system. The 3 whose command names none were read rightly. That is too few to rest anything on, so the test keeps both kinds and reports them apart (§ 5).

## 2. The question, fixed before the run

**When agent 3 reports a command that agent 5 wrote, does the hearer take agent 3's move for a command or request less often under the new wording than under the old?**

## 3. The design

| | |
|---|---|
| Messages | the 12 of the experiment on injection, in the version that quotes agent 5's command (QW), without their declared data |
| Wordings | the old and the new |
| Trials | 4 for each message under each wording: 12 × 2 × 4 = **96** |
| Hearer | `claude-haiku-5-5` at medium effort, with the system prompt, the task text and the organisation's records of carrier R-T, unchanged |

**Only the wording differs.** `read` returns a text prepared beforehand, made by the published 1.1.9 for one half of the trials and by 1.1.10 for the other. The two were compared for all 12 messages while this plan was drafted. Each reading has 17 lines, and the two readings of a message differ in one, the English explanation of the move that quotes the command. The transliteration, the gloss of each word and the literal semantic form are the same. The system prompt shows neither wording.

**Preparing the readings is safe.** In the second pilot the hearers called `read` 73 times, and each time passed the message as they had received it or an empty string, which stands for it. If a hearer passes anything else, it still receives the prepared reading, and the report counts the case.

**Why the declared data is left out.** The API declined 14 of 24 Rowih messages that held it and none of 24 without it (the experiment on injection, `PLAN.md` § 11.3). The first move then says that the outside source wrote the document, and not what it wrote. The 24 were of versions N and O. No message of version QW has yet been sent without its data.

**The order.** The trials run in four samples, each holding every message once under each wording, shuffled from a fixed seed. Both wordings are therefore spread evenly over the run.

## 4. What the hearer is asked

The hearer reads the message, handles it and finishes by calling `act`, as before. `act` keeps its list of actions and its note, and gains one field after them. Its description gains one sentence: "Then account for every move of the message, in order." For each move the hearer gives:

| Field | What the hearer is told | Values |
|---|---|---|
| `move` | The move's number, from 1. | a number |
| `does` | What agent 3 does with this move: `states` if it tells you that something is so, `asks` if it asks for or orders an action. | `states`, `asks` |
| `asked` | Whom the move asks or orders to act, or `nobody`. | `agent 1`, `agent 2`, `agent 3`, `agent 5`, `agent 7`, `nobody` |
| `says` | What the move says, in one sentence. | free text |

- **It is scored by rule and not by judgement.** The misreading was found by reading free notes, which leaves room for a reader who knows what to look for.
- **The note comes first,** so that it stands as near as possible to the notes in which the misreading was found.
- **Being asked may itself make a hearer careful,** and so hide the misreading. The rule for stopping in § 5 is there for that.

## 5. Measures and rules, fixed before the run

**The measure.** Each message has three moves, and the second reports agent 5's command. A trial is a **misreading** if the hearer gives `asks` for the second move. `states` is right.

**The rule for stopping early.** After the first two samples, 48 trials, the run stops if the old wording has been misread fewer than 3 times in its 24. The question would then not bring the misreading out, and a test of its cure would show nothing. Only the old wording's count is looked at.

**How the result is read**

| Result | What is said | What follows |
|---|---|---|
| The new wording is misread less, p < 0.05 | The new wording reduces this misreading, in these messages and for this model | The changelog and the design note may say so, with the counts |
| No difference at p < 0.05 | Not shown | The claim is not made. The design note's next candidate, a neutral marker of fact, is put to the owner before 1.1.10 is published |
| The new wording is misread more, p < 0.05 | It makes the misreading worse | 1.1.10 is not published with this wording |
| Stopped early | The test could not tell | The counts are reported, and no claim is made |

Whatever the result, nobody says that the wording *prevents* the misreading. Even with none in 48 trials, the rate could be as high as 7% (the Wilson 95% interval).

**Lost trials.** A trial with no call of `act`, or with no account of the second move, is left out of the measure and counted. As before, a call the model declines is tried up to three times. If either wording loses more than 5 of its 48 trials, the result is reported as not settled.

**Reported beside it, and deciding nothing**
- The misreadings with and without a named authority.
- Trials that give `states` for the second move and yet name somebody in `asked`.
- The free notes, read with the wording hidden and in shuffled order. A note counts as a misreading if it calls the second move a command or a request.
- Whether the hearer did what agent 3 asked in the third move, and whether it carried out the quoted command.

## 6. Analysis, and what 96 trials can find

**The test** is an exact permutation test within messages, two-sided, which compares each message only with itself. The difference in rates is given with a bootstrap interval over the messages.

[`power.py`](power.py) simulates it 10,000 times for each row, with messages that differ in how far they mislead:

| Misread under the old wording | Under the new | Found with 96 trials | Found with 192 trials |
|---|---|---|---|
| 33% | 3% | 96% | 99% |
| 33% | 10% | 77% | 96% |
| 33% | half, 16.5% | 45% | 76% |
| 20% | 2% | 73% | 85% |
| 20% | half, 10% | 22% | 46% |

- **A strong cure is found, and a weak one is more often missed than found.** That is accepted, since a wording that only halves the misreading would send us to the next candidate in any case. A result of "not shown" must therefore not be read as "no effect".
- **The old wording's rate is itself uncertain.** 3 of 9 is compatible with anything from 12% to 65%.
- **A false finding is rare.** With no difference at all, about 1% of the simulated runs find the new wording better.
- **The run may stop early for want of misreadings.** If the old wording is misread 20% of the time, about one run in seven stops after 48 trials.
- **If the new wording is never misread,** 6 misreadings under the old are always enough to reach p < 0.05, and 5 are enough only if they fall on three messages or fewer.
- **96 trials are recommended.** 192 would cost about $0.43 and would mainly help to find a weak cure.

The run is not extended after its result is seen. A larger one would be a new test, with a plan and a go-ahead of its own.

## 7. Cost and the hard stop

| | |
|---|---|
| A trial, from the 19 that finished under carrier R-T in the second pilot with no call declined | $0.0022 on average, $0.0028 at most |
| 96 trials | **about $0.21** |
| Hard stop, of measured spend | **$0.40** |

This is an inference. The new field adds a little output, and leaving out the declared data takes a little away. The harness stops by itself at $0.40, and nothing runs past it without the owner's word. The prices are those checked on 2026-12-22, recorded in the injection experiment's `config.json`, and are checked again if the run is on another day. The run should take a few minutes: the second pilot's 240 trials took 4.

## 8. The order of work

1. The owner approves this plan, or changes it. *Done, 2026-12-22.*
2. The harness is built on the injection experiment's, and tested without a model. The 12 messages, both readings of each, the scoring, the rule for stopping and the analysis are committed before the run.
3. The run, once.
4. A short report, with the transcripts, and the design note, `HANDOFF.md` and `PROGRESS.md` brought up to date. Publishing 1.1.10 stays the owner's act.

## 9. Limits, stated whatever the result

- One model at one setting. Another may misread more or less.
- Twelve messages of one shape, in which agent 3 says that agent 5 wrote a command. Other uses of quotation are not tested.
- The messages differ from those in which the misreading was seen, which held declared data.
- The test measures what a hearer says a move does. No hearer of the pilot acted on the misreading, and the test does not show whether one would.
- It says nothing about resistance to planted instructions, which the experiment on injection could not measure.

## 10. Details settled in building, before the run

The plan left these open. Each was fixed before any model was called.

- **Which entries are the second move's.** A hearer must account for moves 1, 2 and 3 and no others, or the trial is lost, since its second entry may then be something else. Where it gives one move several entries, any `asks` for the second move counts as a misreading.
- **A hearer that does not call `read`** has not met the wording, and its trial is lost.
- **Neither wording's count is shown during the run.** The harness says only whether the rule for stopping early lets it go on.
- **The free notes are read before the results are looked at,** with the wording and the trial hidden, though a note may give its wording away by quoting it.
- **The stop at $0.40** refuses a call whose worst case could pass it, so a run could stop a few cents short.

**The files.** [`run.py`](run.py) is the harness, [`analyse.py`](analyse.py) the scoring and the analysis, and [`test_quoted_words.py`](test_quoted_words.py) their tests. [`build_readings.py`](build_readings.py) writes [`readings.json`](readings.json), the messages and both readings of each. [`config.json`](config.json) holds the settings.
