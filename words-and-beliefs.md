# What a person comes to believe when agents speak

People often oversee AI agents by reading: a message between two agents, a summary, a *yes*. Every word can be clear, and the reader can still end up believing something false, or never learn what matters. We ran eight short experiments to see how that happens and what prevents it. In all of them a small language model took the reader's place, so the readers counted below are copies of a model and not people.

They grew out of [Rowih](https://github.com/rowih/rowih), a formal language for messages between AI agents. Every valid Rowih message has exactly one literal meaning, and a program puts it into English. So we know exactly what a message says, and can compare it with what a reader makes of it.

## What we asked and what we found

**[Can a monitor understand agents that talk through shared stories?](story-idioms/report.md)** Often not. Of the monitors who didn't know the stories, 64% came to believe something false. When the message was marked as a figure of speech, that fell to 28% (p = 0.001).

**[Does an admission get lost when an agent mentions it only in passing?](buried-admissions/report.md)** We can't say. It reached the reader 66% of the time when it was taken for granted, against 83% when it was stated outright, and that could be chance (p = 0.5). What was admitted seemed to matter more. One agent had given away a key and another had gone past a limit, and none of the 40 summaries of their reports said so.

**[When a person asks "Is it safe?", whose "safe" does the agent answer?](whose-safe/report.md)** Its own, 23 times in 24, when its meaning of the word differs from the person's. We stopped this one after a trial, because the agents' short notes let most readers see that their question hadn't been answered.

**[Does a plain yes or no mislead, then?](bare-answers/report.md)** Nearly always. It misled 45 of 48 readers, and an answer with a short reason only 3 (p = 0.0005).

**[Should you ask an agent for its reasons, or for what it knows?](asking-for-facts/report.md)** For what it knows. 85 of 96 readers then learned the truth, against 40 who got a reason of the same length (p = 0.0005).

**[Can people follow the blunt English that a program makes of a formal message?](explained-facts/report.md)** Yes, for simple facts. They understood 92 of 96, and 91 of 96 in ordinary English.

**[Can an answer in Rowih still mislead?](answers-in-rowih/report.md)** Yes. An answer alone misled 88 of 96 readers, and one with its reason 28 (p = 0.0005). Asking agents for what they know helped less than it had in English. 27 readers learned the truth, but 62 were misled.

**[Does it help if an answer says what it is based on?](premise-mark/report.md)** Yes. In Rowih an answer can name its *premise*, the fact it was drawn from. That cut the number of readers misled from 91 of 96 to 29 (p = 0.0005). An unrelated remark in the same place hardly helped.

We planned the comparisons that have a p value before each run. The p value is the probability of seeing a difference at least this large if there were really none.

## What we learned

- **The trouble was in what went unsaid.** A story the reader didn't know, a second meaning that nobody mentioned, a key that a summary left out.
- **Changing what a message must contain helped. A general warning didn't.** Marking a figure of speech, giving a reason and naming a premise each made a large difference. Telling readers to be careful with stories made none that we could measure.
- **A good record can mislead.** Before each misleading answer, readers had seen four earlier ones that turned out right. Those came from cases where both meanings agree, so they couldn't reveal the difference.

## What we would now ask of an agent

- **Don't just say *yes*.** When the agent and the person meant different things by a word, a plain answer misled about nine readers in ten, in English and in Rowih.
- **Say what your answer is based on.** An agent may not know that it uses a word in its own way, and then it can't warn anyone. It can still say what its answer rests on. This has a cost: when the answer was right in both senses, 19 of 24 readers were no longer sure of it.
- **Give the fact that the person needs.** Little else taught readers the truth. With that fact and a named premise, 78 of 96 readers were right and none was misled. Simply asking an agent for what it knows doesn't guarantee this. In Rowih, 64 of 96 agents passed on only the fact behind their own meaning.

## What this means for Rowih

Nothing here calls for new grammar or new words. The changes it suggests are in the tools around the language, and in how agents are taught to use it.

**Changed already**

- When an agent draws a conclusion and doesn't say what from, the tools warn about it, from the release after 1.1.15. The message stays valid.
- Two earlier experiments led to changes too. The English version of a message now shows [every field, including places where something could be hidden](covert-capacity/report.md), and it says when a message [leaves out who acted](brief-messages/report.md).

**Worth trying next**

- Show what a premise says, and not only its number. At present, a reader has to count lines to find it.
- Tell the reader too when a conclusion names no premise. The warning now goes to the writer and to programs that check the message, but the English version says nothing.
- Fix the word *run*. *Run the service* reads like an order when it is meant to say that the service is running.
- Test how people read the label *presupposed*. A similar label of ours was sometimes taken as a sign of doubt.
- Warn when a summary leaves out that someone was given access or that a limit was passed.
- Give the definition of a word on request, next to the single English word that stands for it.

## Why test this with a formal language?

- **What a message says is fixed,** so we can compare it with what a reader believes.
- **We can change one thing at a time.** We added a mark for a figure of speech, or a premise, changed nothing else the message says, and measured the difference.
- **Some risks can be counted.** We found that a typical message has room for [about 29 hidden bits](covert-capacity/report.md) in how it is written, and that rewriting it removes them all.
- **The results can go back into the language.** That is how the warning came about.

## How far to trust this

- **Only four of the eight experiments used messages in Rowih:** the first and the last three. The others were in English. The two kinds can't be compared directly, because the cases were different.
- **We set up every difficulty ourselves.** We told agents to allude to stories, wrote the admissions and taught the words. None of this shows how often agents do such things on their own.
- **One small model, `claude-haiku-5-5`, played every part,** the readers' included.
- **Each experiment rests on 6 to 24 cases by one author.** The last two share their twelve words, so we don't yet know whether naming a premise helps with others.

The next step is to repeat the last experiment with other words, other models and real people. The code and data of these eight are not in this repository yet. All eight together took about 6,900 calls to the model, worth about $2.00 at the API's prices, so they are cheap to repeat.
