# Show the Sources

A claim checker for the age of confident AI text. Show the Sources takes any text, a draft, an article, a post, an agent's answer, pulls out every checkable claim, and checks each one against the sources you supply. The output is a Claim Receipt: every claim, its verdict, and the evidence line behind it.

## The Double Strike

Every mechanical check runs twice, through two independent implementations, one in Python and one in shell, and the strikes must agree. Claims and source lines are sealed with sha256 hashes the moment they enter the pipeline, so nothing can change in transit without breaking the seal. Where the two strikes disagree, the claim is HELD by a hard coded rule. No agent resolves it by judgment.

Verdicts are computed by scripts, never by a model's opinion:

- VERIFIED: the values appear in the sources and the statement matches a source line
- CONTRADICTED: the source says otherwise, or a quote does not match word for word
- NOT IN SOURCES: no source supports it, and absence of a source is a verdict, never a pass
- UNVERIFIABLE: an opinion or a prediction, labeled and never scored
- HELD: the two strikes disagreed, and a human has to look

Overall mark: PASS, HOLD, or FAIL.

## Editions

- Lite (free): one source file, the full Double Strike pipeline, the Claim Receipt.
- Pro ($3.99): multiple source files, the consistency pass (the receipt names the most consistent facts and the most fluctuated facts, whose values move between mentions), and the signed receipt. A PASS receipt can be sealed with a name and a date. A HOLD or FAIL receipt cannot be signed.

Both editions are live on Agensi:

- Lite: https://agensi.io/skills/show-the-sources
- Pro: https://agensi.io/skills/show-the-sources-pro

## Requirements

Python 3 and a POSIX shell. No dependencies, no network, no API costs. Everything runs on your own machine.

## License

All Rights Reserved. See LICENSE. The packages here are published for viewing and evaluation; buying an edition on Agensi licenses you to use it as delivered.

By Andrew Stevens (Loretta Compliance).
