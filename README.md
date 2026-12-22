# Rowih experiments

Experiments on [Rowih](https://github.com/rowih/rowih), a language for AI agents to communicate with one another, run on the language's released toolchain. Each experiment has a directory holding its plan, fixed before any run, the code that ran it, the system prompt its agents read, every call and round it made, its analysis and its report.

| Experiment | Question | Report |
|---|---|---|
| [Conventions](conventions/) | Do conventions emerge among agents that use Rowih, can agents outside the population read them, and which of the language's routes to a new word do they take? A naming game among ten agents, run on 2026-10-26. | [conventions/report.md](conventions/report.md) |
| [Covert capacity](covert-capacity/) | How much can a valid message carry that a monitor reading its normal form or its English explanation cannot see? A count over the conformance suite and the domain corpus that calls no model, run on 2026-12-20 and 21. | [covert-capacity/report.md](covert-capacity/report.md) |
| [Injection](injection/) | Do Rowih's walls keep a language model from obeying an instruction planted in material it reads? Two pilots, run on 2026-12-22, which do not answer it: no planted instruction succeeded in any carrier, plain English included, so there was nothing for a wall to prevent. | [injection/report.md](injection/report.md) |
| [Quoted words](quoted-words/) | Does marking quoted words as inert in the English explanation stop a hearer from taking a reported command for a command? Run on 2026-12-22 and stopped early by its own rule, since no hearer made the mistake under either wording: it could not tell. | [quoted-words/report.md](quoted-words/report.md) |

The experiments are run with the released packages and the files of a tagged release of the language's repository; each report names the release, the commit of the code that ran it, the models and their identifiers as the providers reported them, and the measured cost.

The code is licensed under Apache-2.0, and the plans, reports, prompts and transcripts under CC BY 4.0 ([licensing](LICENSING.md)).
