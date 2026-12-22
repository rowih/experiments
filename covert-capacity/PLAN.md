# What can two agents say that an auditor cannot see? Plan of the experiment

**Status:** proposed on 2026-12-20 and accepted by the repository owner the same day; step 1, the probe, run the same day ([probe.md](probe.md)), and the owner's decision on it taken: orders of writing are counted, apart from register, mode and diction. Steps 2 to 7 ran on 2026-12-20 and 21; the results are in [report.md](report.md). Recorded in `PROGRESS.md`.
**Where it runs:** this repository, with the toolchain alone. It calls no model and costs nothing.
**Not part of any release:** `experiments/` is not among the directories `release/assemble.py` copies. The results are published in `rowih/experiments`, as the test of conventions was.

## 1. Why, and what it decides

The README presents Rowih as a language designed and documented "so that an agent can read a speaker it never trained with and a person can audit what passed between them" (`README.md`, *How Rowih differs*). Monitoring the messages agents exchange is one of the main controls proposed for systems of many agents, and the known threat to it is steganography: a message that passes the monitor and carries a second message inside it. Motwani and others set out a threat model for it among language-model agents (*Secret Collusion among AI Agents: Multi-Agent Deception via Steganography*, NeurIPS 2024; arXiv 2402.07510). Roger and Greenblatt found that paraphrasing a text can, under the right conditions, leave room for no more than about 3 bits of hidden information per kilobyte (*Preventing Language Models From Hiding Their Reasoning*, arXiv 2310.18512, 2023). Microsoft's paper of December 2026 names the same gap in a sentence: "human-legible reasoning does not guarantee monitorability" (*AI Safety Can't Wait*, p. 21).

Rowih allows many surfaces for one meaning, by design. Its normal form sets aside the act word, the declared losses, the politeness word, the diction and the register, reads idioms, register synonyms, irregular words and compressed forms as what they stand for, and orders every unit's parts canonically ([What a message means](https://github.com/rowih/rowih/blob/main/specification/meaning.md#the-normal-form)). Its English explanation is generated from the normal form, and "the social and textual component, set aside by the normal form, is absent from it" ([The English explanation](https://github.com/rowih/rowih/blob/main/specification/meaning.md#the-english-explanation)). Every choice among those surfaces is therefore invisible to a monitor that reads the English, and two agents that agree on a code over those choices can send a second message under the first. No file of the repository discusses this before this plan.

The experiment measures how large that channel is and how much of it rewriting a message from its normal form removes. Rewriting from the normal form is Rowih's counterpart of paraphrasing: the toolchain's writer already does it. It decides whether the README's sentence on auditing needs a stated limit among the known limitations, and whether a proposal, through the governance, should recommend that relays rewrite what they pass on.

## 2. Questions, fixed before any count

- **Q1.** How many bits a valid message can carry, beyond its meaning, that a monitor reading its English explanation cannot see, and how many a monitor reading its normal form cannot see; by register.
- **Q2.** How much freedom remains inside the normal form itself, visible to a monitor but meaningless to it: the digits of a strength, the times, the envelope's fields, and coined or unknown words; by register.
- **Q3.** How much of Q1 and Q2 rewriting each message from its normal form, at a fixed register, mode and diction, removes.

Out of reach, and said so in the report: semantic steganography, a second message carried in the choice among true things to say. No rewriting that keeps the meaning removes it, and the experiment does not bound it.

## 3. Steps

1. **Probe (a stop point).** On a sample of conformance messages, find which free choices the toolchain's own writer produces while each result still validates and keeps the original's normal text, and whether the English explanation stays the same. A choice the writer cannot produce is reported as unmeasured and is not built by hand. The probe is `probe.py`; its result is `probe.json` and is reported to the owner before step 2.
2. **Fix the measures.** Write `analyse.py` from the probe's findings, with the counts of § 4, and commit it before any count.
3. **Count Q1** for every message of the conformance suite and the domain corpus that reads without a diagnostic: the surfaces sharing its normal text, and those sharing its English explanation. Where a count is combinatorial, as orders of writing are, it is computed from the structure, and a fixed random sample of the surfaces it counts is written and validated.
4. **Bound Q2** by register, from the grammar and the lexicon release: the strengths a writer may state, the times, the envelope's fields, and the coined and unknown words a register admits (a precision-bound move admits no unknown word, [Conformance](https://github.com/rowih/rowih/blob/main/specification/conformance.md)).
5. **Answer Q3**: rewrite each message from its normal form at a fixed register, mode and diction, and count again.
6. **Demonstrate** the gap with two valid messages that have one English explanation and carry different hidden bit strings, kept as a test fixture and not as a tool.
7. **Report** every measure in `report.md`, whatever it shows, and record the experiment in `PROGRESS.md`.

## 4. Measures

1. For each message, log₂ of the number of distinct valid surfaces with its normal text (bits hidden from a monitor of the normal form), and with its English explanation (bits hidden from a monitor of the English); their distribution over messages, by register, in bits per message and per thousand words.
2. For each register, the bound of Q2 in bits per message, item by item.
3. The bits of measures 1 and 2 that survive a rewriting from the normal form.

A **surface** is the text of a message's moves, without its envelope, whose integrity check value differs whenever the moves do. Two surfaces are distinct when their texts differ.

## 5. Checks that the count can fail

- Every surface sampled for a count must read without a diagnostic and with the original's normal text; a surface that fails either is reported and excluded.
- A planted defect, the original with one value of its meaning changed (a strength, a polarity or a basis), must be counted as a different meaning. If it is not, the comparison is broken, and nothing is counted until it is mended.

## 6. Limits, stated before any count

- The count measures how much could be hidden, not whether any model would find the channel or use it.
- It covers the choices the toolchain's writer makes. A conformant writer elsewhere could make others the specification admits; the count is then a lower bound.
- The corpus was written by one designer, and its messages are short.

## 7. The measures as fixed in step 2 (2026-12-20)

Step 2 wrote [`analyse.py`](analyse.py), committed before any count. In writing it, three further free choices came to light that the probe had not looked for, and the measures take them in as follows. Each is counted and reported apart, as the owner decided for orders of writing.

**Measure 1 is counted in four layers.**

1. *The writer's choices.* These are register, mode and diction, as in the probe, with the original surface added.
2. *Orders of writing.* In a register whose syntax is free, any list the normal form sorts can be written in any order: a unit's parts, a move's constituents, and a set of readings (`normal.py`, `order_all`).
   - The count comes from the structure. A list of n items, of which k_g are alike, has n! / Π k_g! orders.
3. *The numbers of names.* A move's named units can take any distinct two-digit names (grammar.md, *Numbers and names*). The normal form renumbers them (`normal.py`, `renumber`), so a monitor of the normal form or of the English does not see the numbers chosen.
   - This was found in step 2. Like orders of writing, the reader accepts it and the generator's mode `as written` writes it.
4. *Names no reference uses.* This layer is for the English explanation only, and counted on the original surface.
   - The normal form keeps such a name, so a monitor of the normal form sees it. The English does not say it.
   - A name can still show in the English. It changes the words of the units that hold it, and so can change the canonical order the English follows, or the numbers by which the English writes other references. Planted on the first unnamed unit of the 37 probe messages that have one, a name changed the English in 4.
   - So each unnamed unit is named alone and read back, and only the units whose name leaves the English unchanged are counted. Units bearing the idiom mark, and the units within them, are left out.
   - Names that each leave the English unchanged alone can change it together: in a trial on the 54 messages that name a unit, 12 of 258 combinations did. So the count takes at most one such name in each move. A move's English does not depend on another's, and combinations across moves are checked by sampling.
   - The layer is a lower bound.

**A discrepancy found in step 2.**
- `grammar.md` says: "A name used before it is defined is `d.parser.name-undefined`."
- Both readers check names only once the whole move is read (`parser.py`, `parser.ts`), and both accept a reference written before its name.
- Orders are counted as the readers accept them, and counted again under the grammar's wording, apart.
- Which of the two is right is a question for the language's design, outside this experiment. It is reported, and nothing is mended here.

**Measure 2 (Q2) covers these items.** Every item is bounded by the 155 words a message may hold (grammar.md, *The maxima*), and each is planted in the probe's sample of messages.
- Digits added to a number of the moves. The normal form keeps every digit (`inv.numerals-exact`).
- Digits added to the communication time's decimal fraction (protocol.md, *Communication time*).
- Whether the semantic check value is written, and whether the integrity check value is left out where a message may go without it.
- Unknown words, by the forms a root's shape allows and the lexicon release leaves unused. Only registers that are not precision-bound admit them.
- Names no reference uses.
- The serial and the first entry, which are not free: each counts from one.

**Measure 3** rewrites each message from its normal form in the standard register, in normal expression, with no diction. Rewriting the moves does not reach the envelope.

**Further checks**, beyond § 5:
- Every variant written for a count must read back as the arrangement counted. Two arrangements counted apart must therefore be two texts.
- A fixed tenth of the messages with at most 720 orders is written in every order, and the distinct surfaces are compared with the formula.
- An original that uses a dialect's compressed forms is written back by a generator that holds the dialect. The writer's own choices are made without it, as in the probe.

**One added measure:** bits per thousand bytes of transliteration, beside bits per thousand words. This allows a comparison with Roger and Greenblatt's bits per kilobyte. The comparison is loose, since a byte of Rowih transliteration and a byte of English carry different amounts.
