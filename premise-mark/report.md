# Does it help if an answer says what it is based on?

A group of agents calls a file *safe* if agent 5 is watching it. The team has lost the file, but agent 5 is still watching. A person wants to know whether the team still has the file, and asks if it is safe. An agent tells them:

> Agent 2 asserts that agent 5 watch the file (event time now) (observation; certain).
>
> Agent 2 answers agent 1's issue question (entry 5): safe the file (inference; certain).

Both lines are true, as the agents use the word. But a reader will probably conclude that the team has the file.

## What we asked, and why

These are messages in [Rowih](https://github.com/rowih/rowih), a formal language for AI agents, put into English by a program. In Rowih the second line can name the first as its *premise*, the fact it was drawn from. The line then ends *(inference; certain; premise: its own asserted position (entry 5))*.

If naming the premise makes a reader notice that the answer isn't about their question, it is a cheap safeguard. An agent that doesn't realise it uses a word differently can't warn anyone, but it can still say what its answer is based on.

## How we came to ask

We had already seen that [a plain *yes* or *no*](../bare-answers/report.md) misleads in English, and that [asking an agent what it knows](../asking-for-facts/report.md) helps. So we first tried both in Rowih, with twelve words of the language. An agent learned a second meaning for a word and answered a person's question about a new case. It gave the answer alone, or added one or two facts as its reason, or one or two facts as what it knew. When the facts were a reason, the message named them as the answer's premises.

| What the reader got | Learned the truth | Misled | Could not tell |
|---|---|---|---|
| The answer alone | 3 | **88** | 5 |
| With the agent's reason | 15 | 28 | 53 |
| With what the agent knows | 27 | **62** | 7 |

Precise language was no protection: the answer alone misled 88 readers of 96. A reason cut that to 28 (p = 0.0005). Asking for what the agent knows worked much less well than it had in English. It taught the truth a little more often than a reason did (p = 0.04, which is weak evidence), but it misled 62, because two thirds of the agents passed on only the fact behind their own meaning.

We then noticed something we hadn't planned to look at. For 68 questions the agent had chosen the same facts both times, so the two messages differed only in whether they named the facts as premises. Without that, 57 readers were misled. With it, 22 were. A pattern found after the fact needs a test of its own, and that is the experiment on this page.

## What we did

We used the same twelve words. A program wrote five versions of each message. They were the same except for what the table below describes. In one version we put an unrelated remark where the premise would go, to make sure that any extra words wouldn't have the same effect.

A language model played the person, and is the *reader* in what follows. It read one message and answered a plain question about the fact, such as *Does the team have the file now?* There were 600 readings in all.

## What we found

These are the 96 questions where the two meanings give different answers.

| What the message contained | Learned the truth | Misled | Could not tell |
|---|---|---|---|
| The agents' fact | 0 | **91** | 5 |
| The agents' fact, with an unrelated remark | 0 | **86** | 10 |
| The agents' fact, named as the premise | 1 | **29** | 66 |
| Both facts, the agents' and the person's | 69 | 6 | 21 |
| Both facts, with the agents' named as the premise | **78** | **0** | 18 |

- **Naming the premise cut the number of readers misled from 91 to 29** (p = 0.0005). It helped with all twelve words.
- **It wasn't just the extra words.** An unrelated remark in the same place hardly helped (86 misled, p = 0.0005 against the premise).
- **Naming the premise protects readers but doesn't inform them.** Most of them now said that they couldn't tell. To learn the truth, they needed the fact itself.
- **The two together worked best.** With the needed fact and the named premise, 78 of 96 readers were right and none was misled. We can't say whether the premise added to the number who were right, because 78 against 69 could be chance (p = 0.2).
- **It has a cost.** When both meanings agreed and the answer was right in every sense, all 24 readers understood it without the premise. With the premise named, 19 of the 24 were no longer sure.

## What this means

**For AI safety.** Make agents say what their conclusions rest on. It doesn't depend on the agent noticing a problem, and it turned most false beliefs into honest doubt. It is no substitute for telling people what they need to know.

**For Rowih.** This experiment changed the language's tools. An agent can call something an inference without saying what it was inferred from, and the tools used to say nothing about it. From release 1.2.0, they give a warning. The message stays valid, but its writer, and any program that checks it, is told that a reader can't see what the claim rests on. The experiment also points to a further improvement: the English version names a premise only by its number, so a reader of a longer message has to count lines to find it.

## How far to trust this

- These are the same twelve words on which we first noticed the effect, all chosen by one person. We don't yet know whether it holds for other words.
- We built the difference in meaning ourselves. The experiment doesn't show that agents develop private meanings, or that they would name the right premise.
- The unrelated remark was shorter than the premise, so it isn't a perfect comparison.
- The person was told that the agents tell the truth.
- One small model, `claude-haiku-5-5`, played the person.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

[`readings.jsonl`](readings.jsonl) has one line for each reader: what it was shown, what it believed and what was true. [`earlier-readings.jsonl`](earlier-readings.jsonl) has the same for the first experiment described above. [`instructions.md`](instructions.md) has the instructions that the agents and readers were given, with examples. [`count.py`](count.py) counts both tables again and repeats the tests. The toolchain was release 1.1.15.
