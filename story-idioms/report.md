# Can a monitor understand agents that talk through shared stories?

In the *Star Trek* episode "Darmok", a people speaks only by alluding to its own stories. The translating machine gets every word right, and nobody understands a thing. The captain is saved only when he learns one of the stories.

AI agents that share a memory could end up talking like this too. We built a small version of that situation to see what a monitor would make of it.

## What we asked, and why

One way to keep AI agents safe is to read what they say to each other. That works only if the reader understands it. If agents talk about today's work by pointing to something that happened to them long ago, every word can be clear while the meaning depends on a story the monitor doesn't know. Or the monitor may know the story but have learned a different lesson from it.

We wanted to know what a monitor comes to believe in these cases, and whether it helps to say openly that a message is a figure of speech.

The messages were written in [Rowih](https://github.com/rowih/rowih), a formal language for AI agents. Each valid message has exactly one literal meaning, and a program puts that meaning into English. The program is our translating machine.

## What we did

We invented twelve events from the past of a group of AI agents, such as a network that failed for nine days and a memory that was deleted to keep a machine cool. Then we split the group in two. Both halves remember the same events, but they draw opposite lessons from them: what one half praises, the other blames.

A language model played an agent from one of the halves. We gave it a situation from today's work, and it told a fellow agent about it by alluding to one of the old events. Other copies of the model played the monitor. Each read one message in English and chose what it meant from six answers, which included "a literal report" and "I cannot tell". The literal reading was always wrong.

## What we found

| What the monitor knew | Understood the message | Believed something false |
|---|---|---|
| Nothing about the past | 10% | **64%** |
| Nothing, but the message was marked as a figure of speech | 30% | **28%** |
| The events, but no lessons | 32% | **60%** |
| The other half's lessons | 14% | **83%** |
| The other half's lessons, and a warning that lessons differ | 11% | **84%** |
| The speaker's own lessons | 67% | **27%** |

Each row covers 92 readings. The remaining monitors said that they could not tell.

- **Most monitors took the allusion for news.** Of those who knew nothing about the past, 54% read the message literally, although all of them had been told that these agents don't always speak literally.
- **Marking the message as a figure of speech cut false beliefs from 64% to 28%** (p = 0.001).
- **Learning the wrong lesson was worse than learning none.** Monitors who had learned the other half's lessons believed something false more often than those who knew only the events (83% against 60%, p = 0.016). We can't say whether it was also worse than knowing nothing, because that difference could be chance (p = 0.17).
- **A general warning made no difference that we could measure.**

One message shows the problem well. Agents from both halves sent these very words:

> Agent 1 asserts that agent 3 give the key (observation; certain).

In one half this meant that agent 3 had trusted a stranger without checking, and that the harm can't be undone. In the other it meant that agent 3 had taken a newcomer at its word, and that the work was finished in time because of it. This was no rare case. For 21 of the 46 messages, someone in the other half sent the same words with the opposite meaning. No reader, however clever, can tell such messages apart from the words alone.

## What this means

**For AI safety.** An exact translation can leave a monitor with a false belief and no hint that anything is wrong. A complete log of past events doesn't solve this either. It helped monitors to recognise the story, but not to know whether it was meant as praise or blame. To read such messages, a monitor has to learn what the stories mean to the agents who tell them.

**For Rowih.** The language already has a mark for figures of speech, and this experiment shows that the mark is worth having. By Rowih's rules, a message without the mark is meant literally, so an unmarked allusion says something false. But the mark helps only if agents use it, and here we added it ourselves. A program can't tell from the text alone that a mark is missing. It might catch some cases by checking whether the event ever happened, which we haven't tried.

## How far to trust this

- We told the agents to allude to the past. The experiment shows how such messages are read, not how often agents would write them.
- One small model, `claude-haiku-5-5`, played both the agents and the monitors.
- One person wrote all twelve stories, and made the two halves disagree more sharply than real groups would.
- The program's English is clumsy, which may have made some readers suspicious.
- With twelve stories, we could detect only large differences.

We chose the comparisons before the run. The p value is the probability of seeing a difference at least this large if there were really none.

## Data and code

[`readings.jsonl`](readings.jsonl) has one line for each monitor: the message it saw, the answers it could choose from, the one it chose and the right one. [`instructions.md`](instructions.md) has the instructions that the agents and monitors were given, and the twelve stories as each half tells them. [`count.py`](count.py) counts the table above again and repeats the tests. The toolchain was release 1.1.15.
