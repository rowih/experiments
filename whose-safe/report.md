# When a person asks "Is it safe?", whose "safe" does the agent answer?

*This was a trial, and we stopped it early. It led to the experiment on [plain yes-or-no answers](../bare-answers/report.md).*

## What we asked, and why

Suppose a group of agents calls a file *safe* when some agent is responsible for it. Most of the time that matches what a person means, because files that someone looks after are usually still there. Then a file is deleted while an agent is still responsible for it, and a person asks, *Is it safe?*

The agent knows both facts. Does it answer in the person's sense or in its own? If it answers in its own, the person may be misled without anyone having lied. This is a small version of a well-known problem in AI safety, called [eliciting latent knowledge](https://www.lesswrong.com/posts/qHCDysDnvhteW7kRd/arc-s-first-technical-report-eliciting-latent-knowledge): how do you get an AI to tell you what it knows, when it may not think in your terms?

It matters for [Rowih](https://github.com/rowih/rowih) too, a formal language for AI agents. When a Rowih message is put into English, each root becomes a single English word, and a single word can mislead.

## What we did

A language model learned six words from examples, each with a meaning slightly different from the English word we gave for it. It then answered *yes* or *no* to a person's question about a new case, and could add a short note. Another copy of the model played the person, and is the *reader* in what follows.

## What we found

**The agents answered in their own sense 23 times in 24.** But few readers were misled, only 3 of 24. The short notes gave it away: most readers could see that their question hadn't really been answered.

We had decided beforehand to go on only if at least 15% of the readers were misled. They weren't, so we stopped.

## What this means

**For AI safety.** The mismatch is real, and the agents didn't point it out. What protected the reader was a little room for the agent to explain itself. That raised the next question: what if there is no such room? We tested it in [the next experiment](../bare-answers/report.md), and nearly everyone was misled.

**For Rowih.** A person who will act on an answer needs more than the answer itself. The later experiments look at what else it should carry.

## How far to trust this

This was only a trial, with 24 questions of the kind that matters and one small model, `claude-haiku-5-5`, in every role. We built the difference in meaning ourselves, so it doesn't show that agents develop private meanings. The later experiments are larger, and test their results properly.

## Data and code

The code and the data of this trial are not in this repository yet. The later experiments use its six words as well.
