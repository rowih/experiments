# What a person comes to believe when agents speak

People often oversee AI agents by reading: a message between two agents, a summary, a *yes*. Every word can be clear, and the reader can still end up believing something false, or never learn what matters. We ran a series of short experiments to see how that happens and what prevents it.

They grew out of [Rowih](https://github.com/rowih/rowih), a formal language for messages between AI agents. Every valid Rowih message has exactly one literal meaning, and a program puts it into English. So we know exactly what a message says, and can compare it with what a reader makes of it.

In all of the experiments a small language model took the reader's place. The readers counted here are copies of a model, not people.

## What we learned

- **The trouble was in what went unsaid.** Monitors read allusions to [stories they didn't know](story-idioms/report.md) as news. Readers took [a plain *yes*](bare-answers/report.md) in their own sense of a word when the agent meant another.
- **Changing what a message must contain helped. A general warning didn't.** Marking a figure of speech, giving a reason and [naming what an answer is based on](premise-mark/report.md) each made a large difference. Telling readers to be careful with stories made none that we could measure.
- **A good record can mislead.** Before each misleading answer, readers had seen four earlier ones that turned out right. Those came from cases where both meanings agree, so they couldn't reveal the difference.

## What we would now ask of an agent

- **Don't just say *yes*.** When the agent and the person meant different things by a word, a plain answer misled about nine readers in ten, in English and in Rowih.
- **Say what your answer is based on.** An agent may not know that it uses a word in its own way, and then it can't warn anyone. It can still say what its answer rests on. This has a cost: when the answer was right in both senses, 19 of 24 readers were no longer sure of it.
- **Give the fact that the person needs.** Little else taught readers the truth. [Asking an agent for what it knows](asking-for-facts/report.md) can bring that fact out, but doesn't guarantee it.

## What this means for Rowih

Nothing here calls for new grammar or new words. What has changed is in the tools around the language. When an agent draws a conclusion and doesn't say what from, they now warn about it, from release 1.2.0. The message stays valid.

The experiments also point to things we haven't changed yet. The English version of a message names a premise only by its number, so a reader has to count lines to find it. It also doesn't tell the reader when a conclusion names no premise at all.
