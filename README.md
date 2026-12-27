# Rowih experiments

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between AI agents. Every message has exactly one literal meaning, and a program can check the message and put it into English. The aim is to let people see what agents say to each other, and rely on what they see.

That is a claim, and claims need testing. Each experiment here asks one question about whether agents can keep something from the people who watch them, on purpose or by accident. Two of the answers have already changed the language's tools, and all three matter to anyone who hopes to keep AI agents safe by reading their messages.

| Question | What we found | What follows |
|---|---|---|
| [How much could two agents hide in a message that looks harmless?](covert-capacity/report.md) | About 29 bits in how a typical message is written, all of it removed by rewriting the message in a standard way. The time field had room for about 226 more, which rewriting doesn't touch. | A monitor has to see every field of a message. Rowih's English version now shows them all. |
| [If agents must be brief, do they develop a private code?](brief-messages/report.md) | Partly. Under a tight word limit, partners understood 60% of each other's messages and outsiders 35%. With no limit there was no gap. | Tight limits make agents harder to oversee. Rowih's English version now says when a message leaves out who acted. |
| [When agents invent new words, can outsiders understand them?](conventions/report.md) | Yes, 30 times out of 30, in an easy test with the language's tools at hand. | Building new words from public parts works, and we see no reason to change it. |

## How to read the results

These are small experiments. In the two that involve AI agents, one small language model, `claude-haiku-5-5`, played all of the agents, in games made up for the purpose. They show what can happen and what helps, not how often it happens in real life. Each page says how far to trust its result.

Each folder has the report, the code and the data. To run the code, put the folder under `experiments/` in a copy of [the language's repository](https://github.com/rowih/rowih), at the release its report names. The code is licensed under Apache-2.0 and everything else under CC BY 4.0 ([licensing](LICENSING.md)).
