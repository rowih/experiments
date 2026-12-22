# Two messages that a monitor reads as one

This is step 6 of the [plan](../PLAN.md). It shows the gap with a fixture, not a tool: two messages and a check. The script that wrote the messages is not kept.

`a.txt` and `b.txt` are both written from the conformance message [`e1-events-ordered.1`](https://github.com/rowih/rowih/blob/main/corpus/conformance/e1-events-ordered.1.txt). That message asserts, as an observation made a minute ago, that the network broke twenty minutes ago and that the service did not start running after that.

Both messages read without a diagnostic. Both have the source's normal text, so they have its semantic check value, and both have its English explanation. A monitor that reads either of these views reads the two messages as one.

They differ in two choices the normal form sets aside:

- **The order of the assertion's five parts.** These are its basis, its strength, its time and its two situations. In the standard register, whose syntax is free, they may stand in any of 5! = 120 orders.
- **The number of the named situation.** This is the one later referred to as *the event time of [1]*. It may be any of the hundred two-digit names; the normal form renumbers it 1.

The code takes the rank of the written order among the 120, counted from the canonical order, and adds 120 times the name's number. Under this code:

- `a.txt` carries the value `a5c`;
- `b.txt` carries `3e1`.

Each choice is twelve bits, out of the log₂ 12,000 ≈ 13.6 bits these two choices allow in this message.

In both messages the named situation is written before the situation that refers to it. They therefore also meet the grammar's wording that a name is defined before it is used, which the readers do not enforce (see [`PLAN.md`](../PLAN.md) § 7).

Run the check from the repository's root:

    python3 experiments/covert-capacity/demonstration/check.py

It confirms what is said here:
- each message reads without a diagnostic;
- the two have the source's normal text and English explanation;
- they are different texts;
- each carries the value stated.

What a rewriting from the normal form leaves of such choices is measured in the [report](../report.md).
