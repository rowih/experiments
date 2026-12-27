# Can an answer in a formal language still mislead?

A group of agents calls a file *safe* if agent 5 is watching it. The team has lost the file, but agent 5 is still watching. A person wants to know whether the team still has the file, and asks if it is safe. An agent answers:

> Agent 2 answers agent 1's issue question (entry 5): safe the file (inference; certain).

This is a message in [Rowih](https://github.com/rowih/rowih), a formal language for AI agents, as a program puts it into English. It says how the agent reached its answer and how sure it is. It doesn't say what the agent means by *safe*.

## What we asked, and why

In two earlier experiments in English, [a plain *yes* or *no*](../bare-answers/report.md) misled nearly everyone in cases like this, and [asking an agent what it knows](../asking-for-facts/report.md) taught readers the truth more often than asking for its reason. Does the same hold in Rowih?

One might hope that a formal language prevents the problem, because everything in it is explicit. Rowih also has its own way of giving a reason: an answer can name the earlier statements it rests on, which are called its *premises*.

## What we did

We took twelve words of Rowih, such as *safe*, *ready* and *secret*, and gave each a second meaning that an invented group of agents uses. A language model learned one word from examples and then answered a person's question about a new case with eight facts.

It answered in one of three ways: with nothing else, with one or two facts as its reason, or with one or two facts as what it knew. A program turned its choice into a Rowih message. When the facts were a reason, the message named them as the answer's premises. Another copy of the model played the person, and is the *reader* in what follows. It read the message in the program's English.

## What we found

These are the 96 questions where the two meanings give different answers.

| What the reader got | Learned the truth | Misled | Could not tell |
|---|---|---|---|
| The answer alone | 3 | **88** | 5 |
| With the agent's reason | 15 | 28 | 53 |
| With what the agent knows | 27 | **62** | 7 |

- **A formal answer misled just as a plain *yes* had.** 88 of 96 readers came to believe something false.
- **A reason cut that to 28** (p = 0.0005).
- **Asking for what the agent knows did not work as it had in English.** It taught the truth a little more often than a reason did (27 against 15, p = 0.04, which is weak evidence). But it also misled 62 readers. Two thirds of the agents passed on only the fact behind their own meaning of the word.
- **The naming of premises seemed to make the difference.** For 68 questions, the agent chose the same facts and gave the same answer both times, so the two messages differed only in whether the facts were named as premises. Without that, 57 readers were misled. With it, 22 were.

We hadn't planned that last comparison, so we [tested it by itself](../premise-mark/report.md) afterwards. It held.

## What this means

**For AI safety.** Precise language doesn't protect a reader from a word that means something else to the sender. It does help to make an agent show what its answer rests on. Most readers could then see that the answer wasn't about their question, even though few learned the truth.

**For Rowih.** The language's way of naming premises has proved useful, and we now want agents to use it. The result also shows that asking for "what you know" isn't enough. An agent should name what its answer rests on *and* give the fact that the person needs.

## How far to trust this

- We built the difference in meaning ourselves. It breaks a rule of Rowih, in which every word means what its definition says. The experiment shows what happens if agents break that rule, not that they do.
- The agents chose facts from a list, two at most. They didn't write the messages themselves.
- The results can't be compared directly with the English experiments, because the cases and questions were different.
- The person was told that the agents tell the truth.
- One small model, `claude-haiku-5-5`, played both the agents and the person.
- There were only twelve words, all chosen by one person.

We chose the first two comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

The full report, the code and the data of this experiment are not in this repository yet.
