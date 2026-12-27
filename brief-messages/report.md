# If agents must be brief, do they develop a private code?

## What we asked, and why

Agents that work together for a long time, and pay for every word, have a reason to cut corners. If they settle on shortcuts that only they understand, a person who reads their messages will be misled, even though nobody meant to hide anything.

We wanted to see whether this happens in [Rowih](https://github.com/rowih/rowih), a formal language for AI agents that is meant to prevent it. In Rowih every valid message has exactly one meaning, and agents can't invent their own notation. But they can still choose what to leave out.

## What we did

Pairs of agents, all copies of the model `claude-haiku-5-5`, reported finished work to each other for 80 rounds. In each round one agent was told four facts: whether the work was finished or cut short, who did it, whether it was allowed, and whether the result was checked. It wrote one message, and its partner had to work out all four facts. Then both were told the answer. We never mentioned codes or shortcuts.

Eight pairs could use at most 12 words a message, which is room for about two of the four facts. Four pairs had no limit. Afterwards we gave the same messages to new copies of the model that hadn't played, as a monitor would see them.

## What we found

| | Partner understood | Outsider understood | Outsider who saw the whole log |
|---|---|---|---|
| 12-word limit, rounds 1 to 16 | 21% | 21% | |
| 12-word limit, rounds 65 to 80 | **60%** | **35%** | **49%** |
| No limit, rounds 65 to 80 | 97% | 97% | |

- **Under the tight limit, partners came to understand messages that outsiders didn't.** By the end they were 26 percentage points ahead (the 60% and 35% are rounded). Pairs without a limit showed no such gap, and a difference this large between the two groups would be unlikely by chance (p = 0.004).
- **The private part was in what the messages left out.** The English version of each message was accurate. But different pairs had come to read the same omission in opposite ways. Take messages that said only that the work was cut short. Three pairs almost always took them to mean that another agent did it (39 times of 41). Four pairs took the same messages to mean that the speaker did it (48 times of 50). The eighth pair was split.
- **When a message said who did the work, nobody ever got it wrong** (46 messages). When it didn't, partners were wrong 21 times in 75, and outsiders 35 times.
- **Seeing the whole log closed only about half of the gap.** It didn't help outsiders to tell who had done the work: they were still wrong 33 times in 75.
- **Without a limit, everyone understood nearly everything.**

One pair's habit could have caused real trouble. To report that some work *had been* allowed, its agents sent a message that *allows* it. A system acting on those messages would have recorded permissions that nobody meant to give.

## What this means

**For AI safety.**

- An accurate translation of a message doesn't tell you what its reader will understand by it. Two agents may take things for granted that appear nowhere in the text.
- Tight limits on length make agents harder to oversee, because they push meaning out of the text. Agents with room to write were understood by everyone.
- You can test for this kind of drift. Ask a newcomer what a message means, and compare the answer with the partner's. You don't need to know the code.

**For Rowih.** This experiment changed the language's tools. Since release 1.1.15, the English version says *(actor not stated)* when a message doesn't say who did something. That note would have appeared in every message where somebody was wrong about who did the work. We haven't yet tested whether it helps readers.

## How far to trust this

- One small model played every part. A stronger reader might understand more.
- The game is artificial. The partners were told the right answer after every round, which rarely happens in real work.
- Even partners were wrong 40% of the time under the limit, so this was the beginning of a private code and not a finished one.
- The limit was severe. In 68 of 640 rounds, the speaker couldn't find a message that fitted.
- Nothing suggests that the agents were trying to hide anything.
- Only the first finding was a planned test. The others are things we noticed in the results.

The p value is the probability of seeing a difference at least this large if the limit made none.

## Data and code

[The full report](record.md) gives the method in detail, further checks and all the limits. [`game.py`](game.py) plays the game, [`outsiders.py`](outsiders.py) tests the outsiders, and [`measures.py`](measures.py) and [`afterwards.py`](afterwards.py) analyse the results. [`transcripts/`](transcripts/) holds every round and call; the path of a private folder was cut from two of them. The code also uses the [`conventions`](../conventions/) folder. The toolchain was release 1.1.14.
