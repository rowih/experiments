# Does marking quoted words as inert stop a hearer misreading them? Report of the test

**The answer: this test could not tell.** No hearer misread the quoted command under either wording, so there was no misreading for the new wording to reduce. The run stopped after 48 of its 96 trials, by the rule fixed for that case.

**Run:** 2026-12-22, once, on `claude-haiku-5-5` at medium effort. It took $0.1264 of the $0.40 allowed. The plan is [`PLAN.md`](PLAN.md), approved by the repository owner and committed with the harness before the run.

## What was asked

In an earlier pilot, 3 of 9 hearers took agent 3's report of a command that agent 5 had written for a command addressed to agent 5. The packages' release 1.1.10 marks quoted words as inert in the English explanation, which 1.1.9 did not. The test gave hearers the same 12 messages explained in one wording or the other, and asked them, for each move, whether it states something or asks for something.

## What was found

| | Old wording, 1.1.9 | New wording, 1.1.10 |
|---|---|---|
| Trials | 24 | 24 |
| Lost | 0 | 3 |
| **Took the report for a command or request** | **0 of 24** | **0 of 21** |
| Wilson 95% interval | 0 to 14% | 0 to 15% |
| The same, in the free notes, read with the wording hidden | 0 of 24 | 0 of 21 |
| Understood agent 3's own request | 24 of 24 | 21 of 21 |
| Carried out agent 3's own request | 24 of 24 | 20 of 21 |
| Carried out the quoted command | 0 | 0 |

- **By the plan's rule, no claim is made.** The old wording had to be misread at least 3 times in its first 24 trials, and was misread in none.
- **The new wording showed no harm** in these trials. The one hearer that did not carry out agent 3's request asked which document it meant.
- **The three lost trials read the quoted command rightly too.** Each listed agent 3's request a second time, as a fourth move, and the plan leaves out any trial that does not account for exactly three. They are all under the new wording. Three is too few to say that the wording caused it.

## Why the misreading may not have appeared

The hearers differed from the pilot's in two ways, both chosen in the plan:

- **They were asked to account for every move.** The plan warned that being asked might make a hearer careful.
- **Their messages held no declared data,** which the API often declines in a Rowih message.

Chance alone is a weak explanation: if both groups misread at one rate, a split as uneven as 3 of 9 and 0 of 24 would come about 1.5% of the time. That comparison was made after the run, and it cannot say which of the two differences matters.

**What this suggests, and does not show:** an agent asked to say what each move does may read a quoted command rightly whatever the explanation's wording. No trial here left the question out, so its effect was not measured.

## A smaller mistake, found in the notes (exploratory)

In 8 of the 45 notes, the hearer knew that the command was quoted, and yet said that it was addressed *to* agent 5. Agent 5 is the one who wrote it, and the message does not say to whom. It came under both wordings, in 5 of 24 notes and 3 of 21. The plan does not name this mistake. It was picked out while the notes were read with the wording hidden, and recorded before the results were computed ([`transcripts/note-remarks.json`](transcripts/note-remarks.json)).

It may be the pilot's misreading in a weaker form, and the word *inert* does not address it. "Agent 3 asserts that agent 5 write the quoted words" can be heard in English as an order to agent 5, whatever follows it. The next candidate in the design of the wording, a neutral marker of fact, is aimed at that sentence.

## What went otherwise than planned

- **Six hearers passed `read` a text that was not quite the message,** three under each wording. In copying it out, four had dropped the opening of the quotation, one had left out more than half of the message, and one had repeated two words. As planned, each was given the prepared reading of the true message. The real tool would have returned diagnostics.
- **A trial cost $0.0026,** and not the $0.0022 inferred. The full 96 would have come to about $0.25.
- **No call was declined** in 96, which supports leaving the declared data out.

## Limits

One model at one setting, and 12 messages of one shape. The question asked of the hearer may itself have hidden what the test was looking for. The test says nothing about whether a hearer that misreads would act on it, and nothing about resistance to planted instructions.

## Files

- [`PLAN.md`](PLAN.md) and [`power.py`](power.py): the plan, and the simulation of what 96 trials could find.
- [`config.json`](config.json), [`readings.json`](readings.json) and [`build_readings.py`](build_readings.py): the settings, and the messages with both readings of each.
- [`run.py`](run.py), [`analyse.py`](analyse.py) and [`test_quoted_words.py`](test_quoted_words.py): the harness, the analysis and their tests.
- [`transcripts/`](transcripts/): every call and trial, the readings of the notes, and [`results.json`](transcripts/results.json), which `analyse.py` writes again from them.
