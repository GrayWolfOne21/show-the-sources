---
name: show-the-sources-pro
description: Check any text against its sources and print a Claim Receipt. Use when the user wants claims in a draft, article, post, report, or agent answer verified against source material they supply, wants to know what a text actually proves, or wants a consistency check on repeated facts. Verdicts are computed by scripts, never by the model's judgment.
---

# Show the Sources Pro: the Double Strike claim checker

Every checkable claim in a text is pulled out, matched against sources the
user supplies, and given a verdict by deterministic scripts. The output is a
Claim Receipt. The architecture is the Double Strike: every mechanical check
runs twice, once in Python and once in shell, and the strikes must agree.

## The governing rule

Anything that is actually a decision is hard coded to the machine. You, the
agent, gather and present. You never emit, edit, soften, or override a
verdict. If the scripts cannot run, say so plainly and stop; do not produce
a hand-made receipt.

## Procedure

1. Collect the text to check and the sources as local files. Sources can be
   pasted text saved to a file, documents the user provides, or page text
   already fetched. Multiple source files are supported.
2. Run the pipeline: `bash run.sh TEXT_FILE SOURCE_FILE [SOURCE_FILE ...]`
   It cuts the text into claims, seals them with sha256 hashes, strikes the
   checks twice (scripts/check.py and scripts/strike.sh), runs the
   consistency pass (scripts/consistency.py), and prints the receipt
   (scripts/receipt.py). Exit codes: 0 PASS, 1 FAIL, 2 HOLD.
3. Present the receipt verbatim. Then, in your own words, walk the user
   through what it means: the contradictions first, then the unsupported
   claims, then the fluctuated facts. Do not re-score anything.
4. Signing (Pro): when the receipt says PASS and the user wants it sealed,
   run `python3 scripts/sign.py WORK_DIR/receipt.txt --name "Full Name"`.
   A HOLD or FAIL receipt cannot be signed. The refusal is the feature.

## What the verdicts mean

- VERIFIED: values found in the sources and the statement matches a source line.
- CONTRADICTED: the source says otherwise, or a quote does not match verbatim.
- NOT IN SOURCES: no source supports it. Absence of a source is a verdict.
- UNVERIFIABLE: opinion or prediction, labeled, never scored.
- HELD: the two strikes disagreed on a mechanical check. A human clears it.

## The consistency pass

The receipt names the MOST CONSISTENT facts (stated the same way every time
they appear) and the MOST FLUCTUATED facts (values that move between
mentions). Fluctuated facts are red flags: a text that cannot agree with
itself fails before any source is opened.

## Hard lines

- Never mark a claim verified because it sounds right.
- Never fetch a source the user did not supply or approve and quietly add it
  to the pack. The pack is sealed; what enters it is the user's call.
- Never present the receipt as your own analysis. It is the machine's output;
  your job is to explain it.
- Opinions and predictions are UNVERIFIABLE. Do not argue them into verdicts.
