# Does it help if an answer says what it is based on?

A group of agents calls a file *safe* if agent 5 is watching it. The team has lost the file, but agent 5 is still watching. A person wants to know whether the team still has the file, and asks if it is safe. An agent tells them:

> Agent 2 asserts that agent 5 watch the file (event time now) (observation; certain).
>
> Agent 2 answers agent 1's issue question (entry 5): safe the file (inference; certain).

Both lines are true, as the agents use the word. But a reader will probably conclude that the team has the file.

## What we asked, and why

These are messages in [Rowih](https://github.com/rowih/rowih), a formal language for AI agents, put into English by a program. In Rowih the second line can name the first as its *premise*, the fact it was drawn from. The line then ends *(inference; certain; premise: its own asserted position (entry 5))*.

In [an earlier experiment](../answers-in-rowih/report.md), fewer readers seemed to be misled when an answer did this. We had noticed it only after the fact, so it needed a proper test. If it is real, it is a cheap safeguard: an agent that doesn't realise it uses a word differently can't warn anyone, but it can still say what its answer is based on.

## What we did

A program wrote five versions of each message. They were the same except for what the table below describes. In one version we put an unrelated remark where the premise would go, to make sure that any extra words wouldn't have the same effect.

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

**For Rowih.** This experiment changed the language's tools. An agent can call something an inference without saying what it was inferred from, and the tools used to say nothing about it. From the release after 1.1.15, they give a warning. The message stays valid, but its writer, and any program that checks it, is told that a reader can't see what the claim rests on. The experiment also points to a further improvement: the English version names a premise only by its number, so a reader of a longer message has to count lines to find it.

## How far to trust this

- These are the same twelve words on which we first noticed the effect, all chosen by one person. We don't yet know whether it holds for other words.
- We built the difference in meaning ourselves. The experiment doesn't show that agents develop private meanings, or that they would name the right premise.
- The unrelated remark was shorter than the premise, so it isn't a perfect comparison.
- The person was told that the agents tell the truth.
- One small model, `claude-haiku-5-5`, played the person.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

The full report, the code and the data of this experiment are not in this repository yet. The words are those of [the earlier experiment](../answers-in-rowih/report.md).
