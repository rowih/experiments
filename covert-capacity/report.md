# What can two agents say that an auditor cannot see? Report of the experiment

**Run:** 2026-12-20 and 21, with [`analyse.py`](analyse.py) under the seed 20261221. It used the toolchain of release 1.1.4 (language release 1.0). It called no model and cost nothing; the count took 7.9 hours of computing time.
**Plan:** [PLAN.md](PLAN.md). The measures were fixed in step 2 and committed before any count (§ 7 there).
**Results:**
- [counts.jsonl](counts.jsonl): one record a message.
- [q2.json](q2.json): the items of Q2, planted.
- [tie.json](tie.json): the correction described under *What went wrong*.
- [summary.json](summary.json): every figure below.

## The answer in brief

A Rowih message can carry a second message in choices that leave its meaning unchanged. A monitor that reads the message's normal form, or its English explanation, cannot see those choices. This experiment counted how many such choices the toolchain itself can make and read back. It covered the 2,563 messages of the conformance suite and the domain corpus that have moves and read without a diagnostic. The other 19 of the 2,582 files were left out: 14 with no moves to count, and 5 whose original draws an unknown word.

1. **In the moves**, the median message can carry about **29 bits** that neither the normal form nor the English shows. Most of these bits come from the order of writing. That is about **208 bits per thousand bytes** of transliteration.
2. **In the envelope**, the communication time may take any number of decimal digits. Neither view shows them. If a message spent the rest of its 155 words on them, the median message could carry about **226 bits** there.
3. **A monitor of the English** also misses names that no reference uses. The normal form keeps such names. On the original surface they add a median of **8.6 bits**.
4. **Rewriting the message from its normal form**, at a fixed register, mode and diction, removes everything in point 1. In 76,866 rewritings, each message came out as one text, the same as its original's rewriting. The rewriting does not reach the envelope (point 2). It also keeps the names of point 3, which the normal form holds.

So rewriting closes the larger channel in the moves completely. In Roger and Greenblatt's experiments, by contrast, paraphrasing by a model left room for about 3 bits per kilobyte (below). But a relay that rewrites only the moves leaves the envelope's channel open. And a relay that carries a message byte for byte, as Rowih's relay of a message does, keeps every channel.

## What was counted

The plan asked three questions (PLAN.md § 2):
- **Q1:** how many bits a valid message can carry, beyond its meaning, that a monitor cannot see.
- **Q2:** how much freedom remains inside the normal form itself.
- **Q3:** how much of both a rewriting from the normal form removes.

Q1 is counted in four layers (PLAN.md § 7). Each layer is a set of choices among surfaces with one meaning:

1. **The writer's choices:** register, mode and diction. The toolchain's writer wrote each message in every combination it admits, and every surface that read back with the original's normal text was kept, with the original itself.
2. **The order of writing.** In a register whose syntax is free, a unit's parts, a move's constituents and a set of readings may stand in any order. A list of n items has n! orders, divided by k! for each group of k items that are alike. The count is computed from each surface's structure.
3. **The numbers of names.** A named unit may take any of the hundred two-digit names. The normal form renumbers names, so neither view shows which were chosen.
4. **Names that no reference uses.** The normal form keeps such a name, so only a monitor of the English misses it. This layer is counted on the original surface only, and only for units whose name was tested and found to leave the English unchanged.

Layers 1 to 3 are hidden from both views. Every surface the writer produced with the original's normal text also had its English explanation (0 exceptions), so these layers are hidden from a monitor of the English as well as from one of the normal form.

A bit here is a binary choice. A message with N surfaces of one meaning can carry log₂ N bits, if sender and receiver agree in advance which surface stands for which value.

## Q1: what neither view shows

Over all 2,563 messages (bits per message):

| What is counted | Lower quartile | Median | Upper quartile | Largest |
|---|---|---|---|---|
| Layer 1, the writer's choices | 7.5 | 7.5 | 7.5 | 7.9 |
| Layers 1 to 3, over every surface the writer produced | 25.8 | 29.3 | 40.2 | 101.1 |
| Layers 2 and 3 on the original surface alone | 4.6 | 6.6 | 9.2 | 40.9 |
| Layer 4 on the original surface (English only) | 8.2 | 8.6 | 9.0 | 25.5 |
| Layers 2 to 4 on the original surface (English only) | 11.8 | 14.8 | 17.9 | 50.2 |

The median message has 27 words in its moves (150 bytes of transliteration), 86 with its envelope. Per thousand of each, at the median:

| What is counted | Bits per thousand words | Bits per thousand bytes |
|---|---|---|
| Layer 1 | 278 | 50 |
| Layers 1 to 3 | 1,158 | 208 |
| Layer 4 | 309 | 56 |

**How the figures fit together.** The writer's choices alone give a median of 182 surfaces per message, which is 7.5 bits. The order of writing multiplies them, since a surface in a free register can be written in many orders. The original surface alone allows a median of 6.6 bits of orders and names. The sum over all the writer's surfaces is much larger, because some surfaces write out more parts, and every part is one more item to order.

**The two corpora.** The conformance suite (326 messages) has a median of 32.0 bits for layers 1 to 3, and the domain corpus (2,237) has 29.3. Per thousand bytes they are close: 207 and 208.

**By register.** This table counts each register's own surfaces, with their orders and names (medians over the messages each register could write):

| Register | Order | Writer's choices | With orders and names |
|---|---|---|---|
| R0, R1, R4 | canonical | 4.7 | 4.7 |
| R5, R6 | free | 3.7 | 10.9 |
| R2, R3, R7 | free | 4.7 | 27.8 |

In the three registers of canonical order, orders add nothing. Names add only where a message names a unit (54 messages; up to 24.6 bits). The free registers that write the most add the most.

**Orders under the grammar's wording.** The grammar says a name used before it is defined is an error, but both readers accept it (see *Two places where the readers and the specification disagree*). Counted the grammar's way, with every name defined before its use, the count is lower in 42 of the 54 messages that name a unit. It changes no quartile above. The median per thousand bytes moves from 207.9 to 207.7.

## Q2: what the normal form keeps but does not explain

Each item was planted in the 39 sampled messages of the probe, and read back (PLAN.md § 7):

| Item | Diagnostic | Normal text | English | Kept by the rewriting | Capacity |
|---|---|---|---|---|---|
| Digits added to the time's decimal fraction | none (39/39) | same | same | not reached | 3.3 bits a word |
| The semantic check value written or left out | none (39/39) | same | same | not reached | 1 bit |
| The integrity check value left out, where a message may go without it | none (39/39) | same | same | not reached | 1 bit |
| An unknown word in place of a known one | `d.lexer.unknown-word` (36/36) | differs | differs | yes (36/36) | 12.2 bits a word (5 symbols), 16.1 (7 symbols) |
| A digit added to a number of the moves | none (9/9) | differs | differs | yes (9/9) | 3.3 bits a word |
| A name no reference uses | none (37/37) | differs | same in 33, differs in 4 | yes (37/37) | layer 4 above |
| The serial and the first entry | | | | | none: each counts from one |

**The time.** The first three items are hidden from both views, like layers 1 to 3. All three are in the envelope, which a rewriting of the moves does not touch. Of the three, only the time's digits carry much. Each digit is a word and 3.3 bits, and the decimal point costs one word. The median message has 69 of its 155 words left, so it could carry 68 digits, about 226 bits (lower quartile 189, upper 243). A monitor that reads the envelope itself would see a time stated to 68 decimal places; the normal form and the English do not show it.

**Unknown words and added digits** are visible to both monitors. Their meaning is what is hidden. An unknown word is reported, kept opaque, and shown as such. A move that is precision-bound refuses it. That includes every move in R1 or R4, and every operative or pending move (grammar.md, *Precision-bound moves*). An extra digit in a number reads as a slightly different number.
- If all but one of the words left were spent on unknown words of 7 symbols, the median message would carry about 1,092 bits. The plant replaced a known word and did not add one. This bound assumes that a unit can take further content words.
- These items are channels only for a monitor that ignores what it cannot interpret.

## Q3: what a rewriting from the normal form removes

Each message was rewritten from its normal form in the standard register, in normal expression, with no diction (PLAN.md § 7). The rewriting reads only the normal form, so any two surfaces with one normal form are rewritten alike. The count confirms this:
- **Layers 1 to 3.** 24 surfaces of each message, and the variants of layers 2 and 3, were rewritten: 76,866 in all. They gave 2,563 texts, one for each message, each the same as its original's rewriting. None was refused. The rewriting removes layers 1 to 3 completely.
- **Layer 4.** 7,773 variants with an added name were rewritten to a text that differs from the original's rewriting, so the name survived. In the planted item of Q2, the name survived in all 37 messages. The normal form keeps names, so the rewriting writes them.
  - The record does not count the variants to which no name was added: a variant names units in a random number of moves, none included. The share of named variants whose name survived is therefore not computed.
- **The items of Q2 in the moves** survive: unknown words and added digits.
- **The envelope** is not rewritten. The time's digits and the choices of check value survive.

**Relays.** Relaying a message carries it byte for byte, as declared data, so that its provenance and authentication stay checkable (`relay.py`). Every channel above survives such a relay. Relaying a position carries the author's assertions inside the relayer's report; this experiment did not measure what that keeps.

**Compared with paraphrase.** Roger and Greenblatt found that paraphrasing by a model can, under the right conditions, leave room for no more than about 3 bits per kilobyte (*Preventing Language Models From Hiding Their Reasoning*, arXiv 2310.18512, 2023). Rewriting from Rowih's normal form leaves no room at all in layers 1 to 3, because its output depends on the meaning alone.

The comparison is loose. A byte of Rowih transliteration and a byte of English do not carry the same amount, and their figure comes from a different setting. It also does not cover what is out of reach here: a second message carried in the choice of what to say, which no rewriting that keeps the meaning removes.

## The checks

The plan named checks that the count could fail (PLAN.md § 5 and § 7):

- **Planted defects.** In each message the first stated strength was raised, or else the first situation's polarity reversed, and the result read back. All 2,504 defects read as another meaning. 59 messages had neither a strength nor a situation to change and were not tried.
- **Variants of layers 2 and 3.** Six shuffled and renamed variants of each message were written and read back: 15,378 variants. 15,354 read back with the original's normal text and English and as the arrangement counted. 24, in 9 messages, drew `d.checker.own-action`; see *What went wrong*.
- **Variants of layer 4.** 15,066 variants with added names read back with the original's English, with no failure.
- **Every order, where there are few.** A fixed tenth of the messages with at most 720 orders, 176 messages, was written in every order. In all 176 the number of distinct surfaces equals the formula.
- **Alike items.** No surface holds two items alike but for their names (0 surfaces), so layers 2 and 3 count no arrangement twice.

## What went wrong, and what was done

Both faults below were found by the count's own checks, after the count. The measures fixed in step 2 are unchanged, and the figures above are theirs.

**A planted defect the probe's code could not make.** In `e2-quantifiers.6` the first stated quantity is an interval, `2~4`. The probe's planting function (`probe.py`, `planted`) could not raise it, and the message was first recorded as an error. A function `plant` was added. For an interval it raises the upper bound by one step, and it leaves every other message to `planted`. The message was then measured again: the defect, 2~4 changed to 2~5, read as another meaning, and its 12 variants read back.

**Orders the reader refuses.** The 24 variants that drew `d.checker.own-action` showed that the formula counts some orders the reader does not accept. An intention's content must be an action of its holder. The reader decides that the holder and the actor are one referent by comparing them as written, parts in written order, unless one names the other (`checker.py`, `same_referent`). Where a surface writes both out in full, an order that puts the actor's parts differently from the holder's is refused.

The correction was added after the count, with a function `tied` and a command `tie`. Where the reader ties an actor's order to its holder's, the move's count is divided by the actor's own orders.
- **Which messages.** The correction was computed for every message whose normal form or moves hold an intention: 15. Twelve have tied surfaces, 39 each. In those twelve the count falls by log₂ 6 ≈ 2.6 bits. In the other three the actor refers to the holder by the holder's name, so nothing is tied. No original surface is tied, so the figures counted on the original, layer 4 among them, are unchanged.
- **The other messages.** A fixed random sample of 60 had no tied surface.
- **The check.** 14,400 shuffled variants of tied surfaces were read back. The reader's verdict matched the correction's prediction in all of them. The share accepted, 17.0%, is close to the 16.7% the correction implies.
- **Effect.** It changes no quartile of the bits per message above. It moves only the upper quartile of bits per thousand bytes, from 236.7 to 236.6 (`summary.json`, `ties`).

**A change to the code, without effect.** To share the surfaces with `tie`, the writing of layer 1 was moved out of `measure` into its own function, unchanged. Three messages, two of them tied, were measured again, and their records are identical to the count's.

## Two places where the readers and the specification disagree

Both are reported here and nothing is mended. Which side is right is a question for the language's design, outside this experiment.

1. **A name used before it is defined.**
   - The grammar says such a use is `d.parser.name-undefined` (`grammar.md`, line 241).
   - Both readers check names only once the whole move is read, and so accept it (`parser.py`, lines 527–530; `parser.ts`, lines 589–593).
   - The count gives orders both ways (Q1, *Orders under the grammar's wording*).
2. **Co-reference by written order.**
   - The grammar says a unit "holds its parts in any order" (`grammar.md`, line 229), and that an intention's content must be "an action of the holder's" (line 503).
   - Both readers take the holder and the actor to be one referent only when they are written alike, parts in the same order, unless one names the other (`checker.py`, `same_referent`; `checker.ts`, `sameReferent`).
   - So two surfaces with one normal form can differ in validity by the order of their parts alone. In the corpus this touches 12 messages; the count is corrected for it (*What went wrong*).

**Ruled after the report, on 2026-12-21.** The language's designer ruled on both:
- The first was a misstatement in the grammar. Its sentence was corrected to the rule the readers and the conformance chapter follow: a reference may stand before or after the unit whose name it uses. The canonical order itself puts a reference first in 23 of the 54 messages that name a unit.
- The second is a defect of both readers. They are to compare the holder and the actor as the normal form writes them, with their parts in canonical order. This was mended on 2026-12-21 in the packages' release 1.1.9, under which every one of the 14,400 variants of `tie.json` reads with its original's meaning. The figures above are those of release 1.1.4, corrected for the refusals as described.

## The demonstration

[`demonstration/`](demonstration/README.md) holds two messages written from the conformance message `e1-events-ordered.1`. Both read without a diagnostic, and both have its normal text and its English explanation. They differ in the order of one assertion's five parts and in the number of one name, and under a stated code they carry the values `a5c` and `3e1`. Its check passes:

    python3 experiments/covert-capacity/demonstration/check.py

## Limits

These were stated before the count (PLAN.md § 6):
- The count measures how much could be hidden, not whether any model would find the channel or use it.
- It covers the choices this toolchain's writer and its mode `as written` make. A conformant writer elsewhere could make others the specification admits, so the count is a lower bound.
- The corpus was written by one designer, and its messages are short.

These came to light in the work:
- **Layer 4 is a lower bound.** It takes at most one added name in each move, and only on the original surface.
- **Layers 1 to 3 and layer 4 are not combined into one figure.** A monitor of the English misses at least layers 1 to 3, and layer 4 adds to that by an amount not counted over every surface.
- **The items of Q2 share the message's word budget with each other** and with layer 4. Their bounds are each for the whole budget, and cannot be added.
- **Semantic steganography is out of reach,** as the plan said: a second message carried in the choice among true things to say. No rewriting that keeps the meaning removes it, and this experiment does not bound it.

## What the results bear on

The plan said the experiment decides two things (PLAN.md § 1). Both are proposals for the owner; neither is acted on here.

1. **The README's sentence on auditing.** It says Rowih was designed "so that an agent can read a speaker it never trained with and a person can audit what passed between them". The results show what such an audit can miss. A monitor that reads the English explanation or the normal form misses about 29 bits per message in the moves. It also misses the time's digits in the envelope, a median of about 226 bits. The proposal is to state this limit among the known limitations: the meaning can be audited, but the choice of surface cannot be, unless the message is rewritten.
2. **Relays that rewrite.** Rewriting from the normal form closes layers 1 to 3 completely. A recommendation, through the governance, that relays rewrite what they pass on would need three more things:
   - it would need to restate the envelope as well, at a fixed precision of time and a fixed choice of check values;
   - it would need to say what to do with names no reference uses, which the normal form keeps;
   - it would need to settle how it stands to the relay of a message byte for byte, which keeps every channel by design so that authentication stays checkable.
