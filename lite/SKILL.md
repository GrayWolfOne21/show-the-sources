---
name: show-the-sources
description: Check any text against one source and print a Claim Receipt. Use when the user wants claims in a draft, article, post, report, or agent answer verified against source material they supply, or wants to know what a text actually proves. Verdicts are computed by scripts, never by the model's judgment.
---

# Show the Sources Lite: the Double Strike claim checker

Every checkable claim in a text is pulled out, matched against a source the
user supplies, and given a verdict by deterministic scripts. The output is a
Claim Receipt. The architecture is the Double Strike: every mechanical check
runs twice, once in Python and once in shell, and the strikes must agree.

## The governing rule

Anything that is actually a decision is hard coded to the machine. You, the
agent, gather and present. You never emit, edit, soften, or override a
verdict. If the scripts cannot run, say so plainly and stop; do not produce
a hand-made receipt.

## Procedure

1. Collect the text to check and one source as local files. The source can be
   pasted text saved to a file, a document the user provides, or page text
   already fetched.
2. Run the pipeline: `bash run.sh TEXT_FILE SOURCE_FILE`
   It cuts the text into claims, seals them with sha256 hashes, strikes the
   checks twice (scripts/check.py and scripts/strike.sh), and prints the
   receipt (scripts/receipt.py). Exit codes: 0 PASS, 1 FAIL, 2 HOLD.
3. Present the receipt verbatim. Then, in your own words, walk the user
   through what it means: the contradictions first, then the unsupported
   claims. Do not re-score anything.

## What the verdicts mean

- VERIFIED: values found in the source and the statement matches a source line.
- CONTRADICTED: the source says otherwise, or a quote does not match verbatim.
- NOT IN SOURCES: no source supports it. Absence of a source is a verdict.
- UNVERIFIABLE: opinion or prediction, labeled, never scored.
- HELD: the two strikes disagreed on a mechanical check. A human clears it.

## Hard lines

- Never mark a claim verified because it sounds right.
- Never fetch a source the user did not supply or approve and quietly add it
  to the pack. The pack is sealed; what enters it is the user's call.
- Never present the receipt as your own analysis. It is the machine's output;
  your job is to explain it.
- Opinions and predictions are UNVERIFIABLE. Do not argue them into verdicts.

## Pro

Show the Sources Pro adds multiple source files, the consistency pass
(most consistent and most fluctuated fact families), and the signed receipt:
a PASS receipt sealed with a name and date, with HOLD and FAIL receipts
refused. It is a separate listing by the same creator.
