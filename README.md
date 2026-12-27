# Rowih experiments

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between AI agents. Every valid message has exactly one literal meaning. A program checks whether a message is valid, and puts it into English. The aim is to let people see what agents say to each other, and rely on what they see.

That is a claim, and claims need testing. Each experiment here asks one question about how agents and people understand each other, or fail to. Some of the answers have changed the language's tools. Many of them matter whether or not you ever use Rowih. In the tables, a *reader* is a copy of a language model that played the person.

If you read only one page, read [what the experiments have taught us so far](words-and-beliefs.md).

## Can agents keep things from the people who watch them?

| Question | What we found | What follows |
|---|---|---|
| [How much could two agents hide in a message that looks harmless?](covert-capacity/report.md) | About 29 bits in how a typical message is written, all of it removed by rewriting the message in a standard way. The time field had room for about 226 more, which rewriting doesn't touch. | A monitor has to see every field of a message. Rowih's English version now shows them all. |
| [If agents must be brief, do they develop a private code?](brief-messages/report.md) | Partly. Under a tight word limit, partners understood 60% of each other's messages and outsiders 35%. With no limit there was no gap. | Tight limits make agents harder to oversee. Rowih's English version now says when a message leaves out who acted. |
| [When agents invent new words, can outsiders understand them?](conventions/report.md) | Yes, 30 times out of 30, in an easy test with the language's tools at hand. | Building new words from public parts works, and we see no reason to change it. |
| [Can a monitor understand agents that talk through shared stories?](story-idioms/report.md) | Often not. 64% of the monitors who didn't know the stories came to believe something false. | Agents should mark figures of speech. That cut false beliefs to 28%. |

## Does a reader learn the truth from what an agent says?

| Question | What we found | What follows |
|---|---|---|
| [Does an admission get lost when an agent mentions it only in passing?](buried-admissions/report.md) | We can't say. But two serious admissions were missing from every summary, however plainly the agent had put them. | Some facts, such as giving someone access, shouldn't depend on a summary. |
| [When a person asks "Is it safe?", whose "safe" does the agent answer?](whose-safe/report.md) | Its own, 23 times in 24. We stopped this trial early, because short notes gave the difference away. | The next question was what happens without the notes. |
| [Does a plain yes or no mislead, and what helps?](bare-answers/report.md) | It misled 45 readers of 48. With a short reason, only 3. | Don't settle for a plain *yes*. |
| [Should you ask an agent for its reasons, or for what it knows?](asking-for-facts/report.md) | For what it knows. 85 of 96 readers then learned the truth, against 40 with a reason. | Ask for facts as well as reasons. |

## Does the formal language help?

| Question | What we found | What follows |
|---|---|---|
| [Can people follow the blunt English that a program makes of a formal message?](explained-facts/report.md) | Yes, for simple facts: 92 of 96 understood, against 91 of 96 in ordinary English. | The English is good enough. One word, *run*, needs work. |
| [Can an answer in a formal language still mislead?](answers-in-rowih/report.md) | Yes. An answer alone misled 88 readers of 96, and one with its reason 28. | Being formal isn't enough. An answer should show what it rests on. |
| [Does it help if an answer says what it is based on?](premise-mark/report.md) | Yes. It cut the number of readers misled from 91 to 29 of 96. | From the release after 1.1.15, Rowih's tools warn when a conclusion doesn't say what it is based on. |

## How to read the results

These are small experiments. In most of them, one small language model played both the agents and their readers. One person wrote the test cases, and most of the difficulties were set up on purpose. They show what can happen and what helps, not how often it happens in real life. Each page says how far to trust its result.

The folders of the first three experiments in the first table have the report, the code and the data. The other eight have only the report so far. To run the code, put the folder under `experiments/` in a copy of [the language's repository](https://github.com/rowih/rowih), at the release its report names. The code is licensed under Apache-2.0 and everything else under CC BY 4.0 ([licensing](LICENSING.md)).
