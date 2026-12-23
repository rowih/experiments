# How much can two agents hide in a message that a monitor reads by its meaning?

Monitoring what agents say to one another is a proposed control on multi-agent systems. Steganography defeats it: two agents agree on a code and hide a second message in choices the monitor ignores. For free text the usual defence is paraphrase, which narrows the channel without closing it. Roger and Greenblatt ([2023](https://arxiv.org/abs/2310.18512)) report that, under the right conditions, it held their best encoding schemes to 3 bits per kilobyte.

[Rowih](https://github.com/rowih/rowih) is a formal language for messages between agents. Every valid message has a *normal form*, one canonical statement of its meaning, from which an English explanation is generated. A monitor would naturally read one of these two. We measured what such a monitor misses, and how much of it disappears when the message is rewritten from its normal form.

## Findings

1. **The median message can hide about 29 bits in how it is written,** or about 208 bits per thousand bytes. Most of this is the order of parts, which the grammar leaves free.
2. **Rewriting from the normal form removes all of it.** This holds by construction, since the rewritten text depends only on the meaning. The count confirms that the implementation does it: 76,866 variants of 2,563 messages came out as exactly 2,563 texts.
3. **The largest channel is outside the content.** The language sets no limit on the timestamp's decimal places, and neither view showed them. The median message has room for about 226 bits there, and rewriting the body leaves them in place. A fixed precision would not be enough. A later review found that the same digits can be written as an exponent, or put in an entry number or in the number of a recipient that does not exist. The remedy is to show a monitor every field: from release 1.1.13 the English explanation states all of them, and says when a timestamp is not in its usual form.

| Where the bits are | Median capacity per message | Removed by rewriting |
|---|---|---|
| Style: register, mode and diction | 7.5 bits | yes |
| Style, order of parts and numbering of labels together | 29.3 bits | yes |
| Labels that nothing refers to (missing from the English, kept in the normal form) | 8.6 bits | no |
| Decimal places of the timestamp (other numbers beside it have similar room) | up to 226 bits | no |

## Method

We took the 2,563 messages of Rowih's test suite and example corpus that have a body and read without error. For each we counted the distinct valid texts with the same normal form. A message with *N* such texts can carry log₂ *N* bits.

Style variants were generated with the language's own toolchain and read back. Orderings and label numbers were counted from each message's structure, and samples were written out and read back to check the formula. As a control, we changed one element of meaning in each message that had one to change; all 2,504 changes were detected. No language model was involved.

[`demonstration/`](demonstration/) holds two messages with the same normal form and the same English explanation that carry different hidden values.

## What this means for monitoring

- **A canonical form turns a statistical defence into an exact one,** but only for the channels it covers. Fields outside it, such as timestamps, addresses and optional checksums, have to be shown to the monitor or fixed by rules of their own.
- **Rewriting conflicts with authentication.** A relay that canonicalises a message breaks any check on its original bytes, and a relay that forwards it unchanged preserves every hidden channel.
- **A report is a middle way.** A relay can state what the author claims instead of forwarding the message. Rowih builds such a report from the meaning, so the author's choices of style, order and numbering do not reach it: 377,155 ways of writing 1,911 claims gave one report for each claim. The price is that the original can no longer be checked. A third of the claims also became too deeply nested to report, and could only be forwarded.
- **Reading the raw text would help too.** In a sample of 39 messages, the toolchain's own writer always produced one order, so a monitor could flag any other. The figures above are for a monitor that reads only the meaning.

## Limits

- This is capacity, not behaviour. We did not test whether any model would find or use these channels.
- A message hidden in the choice of *what to say* survives any rewriting that preserves meaning, and is not measured here.
- The counts cover the variants this toolchain can produce, so they are lower bounds for the language.
- The messages are short, and were written by one designer.
- The comparison with paraphrase is loose. Roger and Greenblatt studied one model hiding its reasoning in English, not two agents using a formal language.

## Data and code

[`analyse.py`](analyse.py) makes the count, [`counts.jsonl`](counts.jsonl) has one record per message and [`summary.json`](summary.json) every aggregate. The toolchain was release 1.1.4. It wrongly refused some orderings of twelve messages, a fault release 1.1.9 mended; correcting the count for them ([`tie.json`](tie.json)) changes no figure above. [`relay.py`](relay.py) counts the reports, with release 1.1.13, into [`relay.json`](relay.json).
