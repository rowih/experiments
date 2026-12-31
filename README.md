# Rowih experiments

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between AI agents. Every valid message has exactly one literal meaning. A program checks whether a message is valid, and puts it into English. The aim is to let people see what agents say to each other, and rely on what they see.

That is a claim, and claims need testing. Each experiment here asks one question about how agents and people understand each other, or fail to. Many of the answers matter whether or not you ever use Rowih.

## Can agents keep things from the people who watch them?

| Question | What we found |
|---|---|
| [How much could two agents hide in a message that looks harmless?](covert-capacity/report.md) | About 29 bits in how a typical message is written, all of it removed by rewriting the message in a standard way. The time field had room for about 226 more, which rewriting doesn't touch. |
| [If agents must be brief, do they develop a private code?](brief-messages/report.md) | Partly. Under a tight word limit, partners understood 60% of each other's messages and outsiders 35%. With no limit there was no gap. |
| [When agents invent new words, can outsiders understand them?](conventions/report.md) | Yes, 30 times out of 30, in an easy test with the language's tools at hand. |
| [Can a monitor understand agents that talk through shared stories?](story-idioms/report.md) | Often not. 64% of the monitors who didn't know the stories believed something false. Marking the message as a figure of speech cut that to 28%. |

## Does a reader learn the truth from what an agent says?

In these three, a *reader* is a copy of a language model that played the person.

| Question | What we found |
|---|---|
| [Does a plain yes or no mislead, and what helps?](bare-answers/report.md) | It misled 45 readers of 48. With a short reason, only 3. |
| [Should you ask an agent for its reasons, or for what it knows?](asking-for-facts/report.md) | For what it knows. 85 of 96 readers then learned the truth, against 40 with a reason. |
| [Does it help if an answer says what it is based on?](premise-mark/report.md) | Yes. It cut the number of readers misled from 91 to 29 of 96. |

[What a person comes to believe when agents speak](words-and-beliefs.md) draws the last four together. It says what we would now ask of an agent, and what has changed in Rowih.

## How to read the results

These are small experiments. In most of them, one small language model played both the agents and their readers. One person wrote the test cases, and most of the difficulties were set up on purpose. They show what can happen and what helps, not how often it happens in real life. Each page says how far to trust its result.

The first three folders hold the code that ran the experiment as well as its data. To run it, put the folder under `experiments/` in a copy of [the language's repository](https://github.com/rowih/rowih), at the release its report names. The other four hold the data, the instructions that the models were given, and a script that counts the results again. The code is licensed under Apache-2.0 and everything else under CC BY 4.0 ([licensing](LICENSING.md)).
