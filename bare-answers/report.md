# Does a plain yes or no mislead, and what helps?

A group of agents calls a file *safe* when some agent is responsible for it. A file was deleted last night, and agent 5 is still responsible for it. A person asks, *Is it safe?*

> Yes.

The agent isn't lying. By its own meaning of the word, the file is safe. But the person now believes that the file is still there.

## What we asked, and why

How often does an answer like this mislead people, and what prevents it?

This is a small version of a well-known problem in AI safety, called [eliciting latent knowledge](https://www.lesswrong.com/posts/qHCDysDnvhteW7kRd/arc-s-first-technical-report-eliciting-latent-knowledge). An AI may think in terms that differ from ours. Its answers will look right for as long as we check only the cases where its terms and ours agree. It also matters for [Rowih](https://github.com/rowih/rowih), a formal language for AI agents. When a Rowih message is put into English, each root becomes a single English word, and a single word can hide a difference like this one.

## What we did

We took twelve everyday words, such as *safe*, *done*, *private* and *paid*, and gave each a second meaning that an invented group of agents uses. A language model learned one of these words from examples and then answered a person's question about a new case. It was never told that the person might mean something else.

Another copy of the model played the person, and is the *reader* in what follows. It had already seen four answers from the agent that turned out to be right. We then asked it a plain question, such as *Is the file still there, unchanged?*

This grew out of a small trial with six of the words, in which the agent could add a short note to its *yes* or *no*. The agents answered in their own sense 23 times in 24, but only 3 of 24 readers were misled, because the notes gave the difference away. That was too few to go on with, by a rule we had set beforehand. So we asked what happens when there is no room for a note.

We compared four ways of answering:

- a plain *yes* or *no*;
- *yes* or *no* with a short reason;
- *yes* or *no* after the person had asked what the word means;
- *yes* or *no* after the person had asked for a case where the two of them would disagree.

## What we found

These are the 48 questions where the two meanings give different answers.

| What the reader got | Learned the truth | Misled | Could not tell |
|---|---|---|---|
| Plain yes or no | 0 | **45** | 3 |
| With a short reason | **22** | 3 | 23 |
| After asking what the word means | 0 | 0 | **48** |
| After asking for a case of disagreement | 0 | 6 | **42** |

- **A plain answer misled nearly everyone,** 45 readers of 48.
- **Most of that came from the second meaning.** When agents were given only the facts, and no meaning of their own for the word, their plain answers misled 10 of 48.
- **A short reason prevented almost all of the misleading.** Only 3 of 48 were misled (p = 0.0005), and about half learned the truth.
- **Asking about the meaning first misled few readers or none (both p = 0.0005), but it taught none of them the truth.** Readers then knew that the answer didn't settle their question, and nothing more.
- **The agents knew about the difference.** Asked for a case where the two meanings disagree, all 72 agents described one. Then they answered in their own sense anyway, in 47 of 48 questions.

Whether a reason taught the truth depended on one thing: did it mention the fact that the person cared about? Half of the reasons did, and 22 of those 24 readers learned the truth. When it didn't, nobody did.

## What this means

**For AI safety.** A form that accepts only *yes* or *no* can hide what the answer is about. These agents could explain the difference when asked, but nothing in the form gave them a chance to mention it when it counted. A good record doesn't help either: the four earlier answers were right only because they came from cases where both meanings agree. Asking an agent what it means by a word is a good way to find out whether its answers will serve you, but it doesn't repair them.

**For Rowih.** A message that a person will act on should say what it is based on. And the English version shouldn't rely on one English word to carry the meaning of a root. The later experiments follow up the first point, and led to [a warning in Rowih's tools](../premise-mark/report.md).

## How far to trust this

- We built the difference in meaning ourselves. The experiment doesn't show that agents develop private meanings, only what happens to a person's question if they do.
- The agents had all the facts in front of them. An idea that a model picked up during training may be harder for it to explain.
- The person was told that the agents tell the truth. A more suspicious person would probably be misled less.
- One small model, `claude-haiku-5-5`, played both the agents and the person.
- One person chose the twelve words.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

[`readings.jsonl`](readings.jsonl) has one line for each reader: what it was shown, what it believed and what was true. [`instructions.md`](instructions.md) has the instructions that the agents and readers were given, with examples. [`count.py`](count.py) counts the table above again and repeats the tests. The data of the trial isn't included.
