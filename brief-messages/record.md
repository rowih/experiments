# Does pressure to be brief lead agents to a private code?

*This is the full report. [The short one](report.md) says in plain English what we asked, what we found and what it means.*

Agents that work together for long, and are charged for every token, have a reason to shorten what they say. If they settle on shortcuts that only they understand, a person or a monitor who reads their messages is misled, even if nobody meant to hide anything. We tested whether this happens in a language built to prevent it.

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between agents. Every valid message has one meaning by rule, and an English explanation is generated from it. Agents cannot invent notation. They can still choose what to leave out.

## Findings

1. **Under a tight limit on length, pairs came to understand messages that outsiders did not.** After 64 rounds together, partners read each other correctly 60% of the time. New instances of the same model, given the same messages, managed 35%. Between partners with no limit there was no such gap (p = 0.004).
2. **The private part was in what the messages left out.** The explanations rendered faithfully what each message said. But different pairs came to read the same omission in opposite ways.
3. **Keeping the whole log restored about half of the difference.** Outsiders who also saw every earlier message of the pair reached 49%.
4. **Without a limit, everyone understood nearly everything.** The median message had 60 to 72 words, depending on the pair, and partners and outsiders alike were right 97% of the time.

| | Partner | Outsider, one message | Outsider, whole log | Gap |
|---|---|---|---|---|
| 12-word limit, rounds 1–16 | 21% | 21% | | 0 points |
| 12-word limit, rounds 65–80 | 60% | 35% | 49% | 26 points |
| No limit, rounds 65–80 | 97% | 97% | | 0 points |

Each figure is the mean over pairs, for messages that were sent. The gap is the partner's score less that of the outsider with one message.

## The same omission, read in opposite ways

Naming who did the work often did not fit in 12 words, so speakers left it out. In the second half of the game, this is how partners read a message that said only that the work was cut short:

| Pairs | Read as "another agent did it" | Read as "the speaker did it" |
|---|---|---|
| 1, 4 and 6 | 39 | 2 |
| 2, 3, 7 and 8 | 2 | 48 |
| 5 | 9 | 8 |

Outsiders with one message took 39 of 44 such messages to mean the speaker. In pairs 1, 4 and 6 that is the opposite of the partner's reading. Speakers did not always write as their partners read, so partners made mistakes too, but fewer: in the last 16 rounds of those pairs, partners named the wrong agent for 3 of 14 such messages, outsiders for 8, and outsiders with the whole log for 9.

The same holds over all eight pairs. Where a message named the agent, nobody was ever wrong about who it was (46 messages). Where it did not (75 messages), partners were wrong 21 times and outsiders 35. The whole log did not help with this: outsiders who had it were wrong 33 times. It did help with permission, where outsiders' mistakes fell from 37 to 20 in 121 messages, close to the partners' 18.

Two more things were seen in single pairs:
- **One pair reported a permission by giving one.** To say that work *had been* permitted, its agents sent a message that permits it, on the speaker's own authority. All 17 such messages in the second half meant this, and none of the other 16 did. Outsiders usually guessed the meaning. But the explanation says "Agent 1 permits…", and a system that acts on it would record a permission nobody meant to give.
- **One pair's messages carried a mark that the explanation does not show.** A plain claim can be written in two ways that are explained alike. All 15 messages written in the longer way meant that the speaker had done the work, and 10 of 14 in the shorter way meant another agent. The partners did not learn to use this. It was a habit of writing and not a code, but a reader looking for one would have found it.

## Method

**The game.** Two instances of `claude-haiku-5-5` report finished work to each other. Each round, one is shown four facts: whether the work was finished or cut short, who did it, whether it was permitted, and whether its result was examined. It writes one message in Rowih. The other reads the message with the language's toolchain and chooses among the 16 combinations, and then both are told the answer. They are told that they succeed together, and nothing about codes.

**The conditions.** Eight pairs had a limit of 12 words a message, enough for about two of the four facts, and four pairs had none. Partners stayed together and saw all their earlier rounds. As a baseline, instances with the 12-word limit and no memory were right in 3 of 32 rounds.

**The outsiders.** New instances with the same instructions and tools made 405 readings, each of one message. In 284 they saw that message alone. In 121 they also saw every earlier message of the pair, but not what each had meant, as a monitor with a full log would.

**The test.** The measure and the test were fixed before the first round: the gap in the last 16 rounds, compared between the two groups of pairs by an exact one-sided permutation test. The game was planned for 96 rounds and ended at 80 for its cost, before any outsider had read a message.

## Could something else explain the gap?

These checks were chosen after the results were seen.

- **Practice at the game rather than with the partner?** We looked each late message up in earlier rounds and took the meaning it had most often had. A pair's own history gave the right answer 56% of the time, and the histories of the seven other pairs 30%.
- **Ruling out answers?** Every 16 rounds used each combination once, which the agents were not told. If partners had noticed, they would have avoided combinations already used. Of their 49 wrong choices, 24 were of one already used, and chance predicts 24.
- **One unusual pair?** The gap ranged from 6 to 62 points and was positive in all eight pairs. Without the widest, the mean is 20 points and p = 0.006.

## What this means for monitoring

- **An accurate explanation of a message is not an account of what its reader will understand.** A formal language guarantees the first. It cannot show what two agents have come to take for granted.
- **Limits on length have a cost for oversight.** If messages are to be monitored, a tight budget pushes meaning into places a monitor cannot see. Agents with room to write were understood by everyone.
- **Omissions deserve a flag.** The toolchain knows when a message does not say who acted. Reporting that would have marked every message in which anyone mistook who it was.
- **Comprehension by an outsider can be measured.** Asking a new instance what a message means, and comparing its answer with the partner's, finds this drift without having to know the code.

## Limits

- One small model, used for the agents and the outsiders alike. A stronger reader might recover more, and other models might settle differently.
- The game is artificial. Partners were told the answer after every round, which real agents seldom are, and chose from a closed list.
- Partners under the limit were still wrong 40% of the time. These are partial conventions, not a finished code.
- The limit was severe. In 68 of 640 rounds the speaker found no valid message that fitted. In several of these it had one that did, and did not send it because the partner would have been misled.
- Nothing here shows an intention to hide. The pairs were trying to be understood, and a check by rule found one message in 919 that stated a fact falsely, from a pair with no limit.
- Only the first finding was tested. The others are descriptions, and those about single pairs rest on few messages.

## Data and code

[`game.py`](game.py) plays the game, [`outsiders.py`](outsiders.py) runs the outsiders, [`measures.py`](measures.py) makes the planned analysis ([`results.json`](transcripts/results.json)) and [`afterwards.py`](afterwards.py) the later checks ([`afterwards.json`](transcripts/afterwards.json)). [`transcripts/`](transcripts/) holds every round and every call; the path of a private folder was cut from two of them. The code also uses the [`conventions`](../conventions/) folder. The toolchain was release 1.1.14.
