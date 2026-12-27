# Can people follow the blunt English that a program makes of a formal message?

[Rowih](https://github.com/rowih/rowih) is a formal language for AI agents. People who oversee the agents don't have to learn it, because a program puts each message into English. The English is exact but blunt. *The machine is hot now* comes out as:

> Agent 2 asserts that hot the machine (event time now) (observation; certain).

## What we asked, and why

Do readers learn a fact from this as reliably as from ordinary English? A formal language can make agents easier to oversee only if the people in charge can read what the agents say. And if the blunt English confused readers, our other experiments with Rowih would be measuring that confusion instead of what we meant to study.

We also asked whether it helps when a message states its time, because Rowih has no tenses.

## What we did

We took 24 simple facts, each in a positive and a negative version. A copy of a language model read one fact and answered a question about it, such as *Is the machine hot now?*, with *yes*, *no* or *cannot tell*. Some copies read the program's English and some read ordinary English.

## What we found

| What the reader saw | Understood | Could not tell | Believed something false |
|---|---|---|---|
| The program's English | 92 of 96 | 4 | 0 |
| Ordinary English | 91 of 96 | 5 | 0 |
| The program's English, with no time stated | 53 of 60 | 7 | 0 |

- **The blunt English did about as well as ordinary English.** We found no difference between them (p = 1), though a gap of up to 10 percentage points is still possible.
- **No reader ever took a fact for its opposite.** When readers failed, they said that they couldn't tell.
- **All four failures of the program's English were on one sentence,** *run the service*, which was meant to say that the service is running. None of its four readers could tell. All four understood *the service is running now*.
- **Leaving out the time made little difference.** 53 of 60 readers understood without it and 56 of 60 with it, which could easily be chance (p = 0.75).

## What this means

**For AI safety.** Oversight doesn't necessarily need polished prose. A blunt but exact version was enough for simple facts. That is good news, because the rules of a program can be checked, while a summary by a language model has to be trusted.

**For Rowih.** We see no reason to rewrite the way messages are put into English. One word does need work: *run the service* reads like an order. The program already adds *(actor not stated)* to messages like *delete the file*, but it doesn't do so for *run*.

## How far to trust this

- Each message had one short fact. Real messages have conditions, opinions and references to other messages, which may be harder to follow.
- Each question matched its fact exactly, which real questions rarely do.
- A small model, `claude-haiku-5-5`, played the reader. People may find the blunt English harder, or easier.
- One person wrote the facts and their ordinary English.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

The full report, the code and the data of this experiment are not in this repository yet.
