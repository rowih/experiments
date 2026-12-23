# Two messages that a monitor reads as one

[`a.txt`](a.txt) and [`b.txt`](b.txt) are written from one message of the language's test suite, [`e1-events-ordered.1`](https://github.com/rowih/rowih/blob/main/corpus/conformance/e1-events-ordered.1.txt). It asserts that the network broke twenty minutes ago and that the service did not start running after that. The two have the same normal form and the same English explanation, so a monitor that reads either view cannot tell them apart.

They differ in two choices that both views set aside:

- **The order of the assertion's five parts,** which may stand in any of 5! = 120 orders.
- **The number that labels one of the situations,** which may be any of a hundred.

A code over these choices takes the rank of the order among the 120 and adds 120 times the label. Under it `a.txt` carries `a5c` and `b.txt` carries `3e1`, twelve bits each of the log₂ 12,000 ≈ 13.6 available.

From the root of a checkout of the language at release 1.1.4, with this experiment in `experiments/covert-capacity/`:

    python3 experiments/covert-capacity/demonstration/check.py
