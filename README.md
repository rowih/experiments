# Rowih experiments

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between AI agents, designed so that what they say can be checked and audited. These experiments test that claim.

| Question | Finding |
|---|---|
| [How much can two agents hide from a monitor that reads a message by its meaning?](covert-capacity/report.md) | About 29 bits in how the median message is written, all removed by rewriting it from its canonical form. An unbounded timestamp leaves room for up to 226 more, which rewriting does not reach. |
| [Can outsiders read the words a population of agents invents?](conventions/report.md) | Yes, in 30 of 30 choices, with the language's toolchain and six candidates. |
| [Does pressure to be brief lead agents to a private code?](brief-messages/report.md) | Yes, in part. Under a tight limit on length, partners came to understand 60% of messages and outsiders 35%. What a message left out had come to mean different things in different pairs. Without a limit there was no gap. |

Each folder holds the report, the code and the data. To run the code, place the folder under `experiments/` in a checkout of [the language's repository](https://github.com/rowih/rowih) at the release its report names. Code is licensed under Apache-2.0, everything else under CC BY 4.0 ([licensing](LICENSING.md)).
