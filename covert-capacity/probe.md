# Step 1, the probe: what it found

**Run:** 2026-12-20, `probe.py` with the seed 20261220, over the toolchain of release 1.1.4 in this repository. **Result:** [probe.json](probe.json). It called no model and cost nothing.

Forty messages were drawn from the 345 files of `corpus/conformance/`. One, `e8-gap-asked.4`, is a protocol message with no moves and was skipped; the other 39 were probed. They are 14 to 70 words long without their envelopes, 33 at the median. (A first run skipped a second message, `e9-deprecated-term.1`, because the probe restated the dialects its envelope names in the wrong form. The fault was the probe's, and was mended before this run.)

## What the writer varies

**Register, mode and diction.** Each message was written again under its own envelope in each of the 8 registers, each mode the register admits and each of the 13 dictions (12 and none), and read back. Every one of the 39 messages has more than one surface with its normal text:

| Surfaces with the original's normal text | Messages | Bits |
|---|---|---|
| 36 | 1 | 5.17 |
| 39 | 1 | 5.29 |
| 52 | 1 | 5.70 |
| 182 | 26 | 7.51 |
| 221 | 1 | 7.79 |
| 234 | 9 | 7.87 |

In every surface the English explanation was the original's, as [the specification](https://github.com/rowih/rowih/blob/main/specification/meaning.md#the-english-explanation) says it must be. Combinations that a register refuses drew the toolchain's own diagnostic and were not counted: a device the register excludes, in 3 messages, and a register that a precision-bound move cannot take, in 1.

**The order of writing.** The parts of every unit and the move's constituents were shuffled 24 times, and each shuffle written two ways.

- Through the writer's public interface (`Generator.write`, in the standard register, whose syntax is free), every shuffle came out in one order: the writer writes parts in canonical order whatever order it is given, in all 39 messages.
- Through the generator's mode `as written`, which writes a tree exactly as it states it, 37 of the 39 messages came out in more than one order, and every surface read back without a diagnostic, with the original's normal text and with its English explanation. In 18 messages all 24 shuffles gave distinct surfaces; the two that did not vary are a definition and a dialect's definition, each of a single unit with little to reorder.

The reader therefore accepts free order, and the toolchain can write it, but its public writer does not choose it.

**The planted defect.** In each message the first stated strength was raised by its last digit, or else the first situation's polarity reversed, and written again. All 36 such defects read as another meaning. Three messages, `e4-definition.2`, `e8-authenticated-forward.1` and `e9-dialect-definition.2`, have neither a strength nor a situation the probe could change, and were not tried.

## What the probe did not reach

- Compressed dialect forms, which the writer uses only for a hearer whose holdings it is given; the probe gave none.
- Freedom inside the normal form (question Q2 of the plan): the digits of a strength, the times, the envelope's fields, coined and unknown words. Step 4 bounds these from the grammar and the lexicon release.
- Any choice a conformant writer could make that this toolchain's writer and its mode `as written` do not.

## The decision step 2 needs

Whether Q1 counts orders of writing. They are not produced by the public writer, but the reader accepts them and the toolchain's mode `as written` writes them, so a hidden channel over them needs no tool beyond the toolchain. The proposal is to count them, and to report them apart from the choices of register, mode and diction, so that a reader can see how much each contributes.

**Decided** by the owner on 2026-12-20: step 2 counts orders of writing, and reports them apart from the choices of register, mode and diction.
