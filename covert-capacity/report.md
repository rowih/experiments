# How much could two agents hide in a message that looks harmless?

## What we asked, and why

One way to keep AI agents safe is to watch what they say to each other. Two agents can get around that by agreeing on a code. They hide a second message in choices that the monitor pays no attention to, such as the order of words or the number of decimal places in a time.

With ordinary text, the usual defence is to have the message reworded before it is passed on. That destroys most hidden messages but not all of them. Roger and Greenblatt ([2023](https://arxiv.org/abs/2310.18512)) found that, under the right conditions, it cut their best codes to 3 bits per kilobyte.

[Rowih](https://github.com/rowih/rowih) is a formal language for AI agents. Every valid message has exactly one standard way of stating its meaning, and a program can produce that version and put it into English. A monitor would naturally read one of the two. We asked how much could be hidden from such a monitor, and how much of it disappears if every message is rewritten in the standard way.

## What we did

We took the 2,563 messages of Rowih's test suite and examples that have any content and are valid. For each we counted how many different messages would have looked the same to the monitor. The more there are, the more a pair of agents could hide by choosing among them. We measure this in bits: 10 bits is enough to pick one of about a thousand prearranged messages.

To be sure that the monitor's view does show a real change, we also altered one part of the meaning in each message that allowed it. All 2,504 changes showed.

No language model took part. This is a measurement of what is possible, not of what agents do.

## What we found

| Where something could be hidden | Room in a typical (median) message | Removed by rewriting? |
|---|---|---|
| Style of wording | 7.5 bits | yes |
| Style, order of the parts and numbering of labels, together | 29.3 bits | yes |
| Labels that nothing refers to (the English leaves them out, the standard version keeps them) | 8.6 bits | no |
| Decimal places of the time | about 226 bits | no |

- **A typical message has room for about 29 hidden bits in how it is written.** Most of that is in the order of its parts, which the grammar leaves free.
- **Rewriting removes all of it.** That is so by design, because the rewritten message depends only on the meaning. We checked it on 76,866 variants of the 2,563 messages, and each one came back as the standard version of its original.
- **The biggest hiding place wasn't in the content at all.** Rowih sets no limit on the decimal places of a message's time, and the monitor wasn't shown them. A later review found that numbers can be hidden in other fields too, such as an entry number or the address of a recipient that doesn't exist.

[`demonstration/`](demonstration/) has two messages that look the same to the monitor and carry different hidden numbers.

## What this means

**For AI safety.**

- With a formal language, rewriting closes some hiding places completely, where rewording ordinary text only narrows them. But it covers only the parts that get rewritten. Times, addresses and checksums must be shown to the monitor or limited by rules of their own.
- Rewriting gets in the way of signatures. A message that has been rewritten no longer matches the signature its author put on it, and one passed on unchanged keeps everything hidden in it.
- There is a middle way: a go-between can report what the author said instead of passing the message on. The author's choices of style, order and numbering then never reach the receiver. We tried this on 1,911 claims, written in 377,155 ways, and each claim always gave the same report. The price is that the receiver can no longer check the original. A third of the claims also became too deeply nested to report, and could only be passed on as they were.
- Reading the original text helps too. In a sample of 39 messages, Rowih's own tools always put the parts in one order, so a monitor could be suspicious of any other. The figures above are for a monitor that reads only the meaning.

**For Rowih.** This experiment changed the language's tools. Since release 1.1.13, the English version shows every field of a message, and says so when a time is written in an unusual way.

## How far to trust this

- This shows what could be hidden. We didn't test whether any model would find or use these hiding places.
- Agents could also hide something in *what* they choose to say. No rewriting that keeps the meaning can remove that, and we didn't measure it.
- We counted only the variants that our tools can produce, so the true figures may be higher.
- The messages are short, and one person wrote them.
- The comparison with ordinary text is a loose one. Roger and Greenblatt studied a single model hiding its reasoning in English, not two agents writing to each other.

## Data and code

[`analyse.py`](analyse.py) makes the count, [`counts.jsonl`](counts.jsonl) has one line per message, and [`summary.json`](summary.json) has all the totals. The toolchain was release 1.1.4. It wrongly refused some orderings of twelve messages, which release 1.1.9 put right, and correcting for them ([`tie.json`](tie.json)) changes none of the figures above. [`relay.py`](relay.py) studies the go-between, with release 1.1.13, and writes [`relay.json`](relay.json).
