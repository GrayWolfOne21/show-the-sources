# Show the Sources Pro

Check any text against its sources and get a Claim Receipt: every checkable
claim listed, with a verdict computed by scripts, not by a model's judgment.

The architecture is the Double Strike. Every mechanical check runs twice,
once in Python and once in shell, and the strikes must agree. Claims and
source lines are sealed with sha256 hashes on entry. A disagreement between
the strikes holds the claim for a human; nobody resolves it by judgment.

Pro adds, over the free Lite edition:
- Multiple source files.
- The consistency pass: MOST CONSISTENT and MOST FLUCTUATED fact families.
- The signed receipt: a PASS receipt can be sealed with a name and date.
  A HOLD or FAIL receipt cannot be signed.

## Files
- `SKILL.md`: the skill itself: procedure, verdict meanings, hard lines
- `run.sh`: one command driver for the whole pipeline
- `scripts/extract.py`: the Cut: claim extraction, evidence pack, hash manifest
- `scripts/check.py`: the Python strike: source matching and verdicts
- `scripts/strike.sh`: the shell strike: independent grep based checks
- `scripts/consistency.py`: fact families, most consistent, most fluctuated
- `scripts/receipt.py`: strike disagreement rule, overall mark, the receipt
- `scripts/sign.py`: seals a PASS receipt with a name and date
- `references/claim-types.md`: the claim taxonomy and the fixed verdict rules
- `examples/`: a source brief, a clean text that passes, and a dirty text
  with planted errors the checker catches
- `evals/`: the planted error test suite

## Requirements
Python 3 and a POSIX shell (grep, cut, sort). No dependencies, no network,
no API costs. Everything runs locally.

By Andrew Stevens (Loretta Compliance). All Rights Reserved.
