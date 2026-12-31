# Should you ask an agent for its reasons, or for what it knows?

A group of agents calls a bill *paid* when one of them has approved it. The supplier has received the money for bill 66, but no agent has approved it. A person asks, *Has bill 66 been paid?*

An agent that is asked for its reason says:

> No. *No agent has agreed to bill 66, so it is not paid yet.*

An agent that is asked for what it knows says:

> No. *Money has reached the supplier, but no agent has agreed to it.*

Both know the same things, and both give the same answer. After the first, a reader believed that the supplier hadn't been paid. After the second, a reader knew that it had.

## What we asked, and why

In [an earlier experiment](../bare-answers/report.md), a plain *yes* or *no* misled nearly everyone in cases like this. A short reason prevented that, but fewer than half of the readers learned what they wanted to know. What would teach them more?

This is a practical question for anyone who oversees AI agents, because someone has to decide what an agent's report must contain. It also matters for [Rowih](https://github.com/rowih/rowih), a formal language for AI agents, in which a message can say what it is based on.

## What we did

We used the same twelve words as before, each with a second meaning that an invented group of agents uses. This time each case came with eight facts. One decided the agents' meaning, one decided the person's, and six were beside the point: the bill is printed on blue paper, it is for 36 chairs.

A language model learned one word from examples and answered a person's question. It gave a plain answer, or an answer with its reason, or an answer with what it knew. Reasons and facts both had to fit in 15 words. In a fourth version the person asked about the fact itself: *Has the supplier received the money for it?* Another copy of the model played the person, and is the *reader* in what follows.

## What we found

These are the 96 questions where the two meanings give different answers.

| What the reader got | Learned the truth | Misled | Could not tell |
|---|---|---|---|
| Plain yes or no | 9 | **73** | 14 |
| With the agent's reason | 40 | 10 | 46 |
| With what the agent knows | **85** | 4 | 7 |
| Asked about the fact itself | **88** | 8 | 0 |

- **Asking for what the agent knows taught the truth twice as often as asking for its reason,** 85 times against 40 (p = 0.0005).
- **The agents knew which facts mattered.** Asked for what they knew, 91 of 96 passed on the fact that the person needed. Asked for a reason, only 40 did. A reason explains the agent's own judgement, and that may rest on something the person never asked about.
- **Readers trusted the facts over the answer.** Even when the *yes* or *no* was still in the agents' own sense, 64 of 75 readers got it right from the facts.
- **Asking about the fact itself worked best overall, but failed on one word every time.** All eight wrong answers were about *accurate*.

## What this means

**For AI safety.** Ask an agent what it knows about a case, not only why it answers as it does. It takes no more room, and you don't have to suspect anything first. To ask about the right fact directly, you would need to know which fact that is, and nothing tells you.

**For Rowih.** A message can say what its answer is based on, or say what the sender knows about the matter. For a person who will act on it, this experiment speaks for the second. But when we tried [the same thing in Rowih](../premise-mark/report.md), agents often passed on only the fact behind their own meaning, and most of the readers were misled. So asking isn't enough by itself.

## How far to trust this

- **The agents had help.** The examples from which they learned a word mentioned only the two facts that mattered, which may be how they knew what to pass on. Real work gives no such hint.
- The other six facts were obviously irrelevant. In real life that is harder to see.
- We built the difference in meaning ourselves. The experiment doesn't show that agents develop private meanings.
- The person was told that the agents tell the truth.
- One small model, `claude-haiku-5-5`, played both the agents and the person.
- One person chose the twelve words.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

[`readings.jsonl`](readings.jsonl) has one line for each reader: what it was shown, what it believed and what was true. [`instructions.md`](instructions.md) has the instructions that the agents and readers were given, with examples. [`count.py`](count.py) counts the table above again and repeats the main test.
