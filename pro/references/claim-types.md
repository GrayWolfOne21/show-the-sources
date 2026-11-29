# Claim types and verdict rules (DS-1.0)

The machine decides. These are the fixed rules the scripts enforce; they are
not guidance for an agent's judgment.

## Checkable claim elements
- Numbers and dates: compared exactly after normalization ($, commas, percent
  signs, and million/billion/thousand suffixes are normalized; the digits must
  match). A swapped or rounded figure is not a match.
- Verbatim quotes: the quoted words must appear in the sources with the same
  wording (case, spacing, and punctuation normalized). A softened or altered
  quote is a misquote.
- Superlatives and absolutes (first, only, largest, never, always, and kin):
  checkable claims. They need source support like any other claim.
- Named entities: anchor the statement to a source line by token overlap.

## Verdicts
- VERIFIED: every value in the claim appears in the sources, and the
  statement matches a source line (content token overlap at or above 0.5).
- CONTRADICTED: a quote fails the verbatim test (misquote), or the closest
  source line covers the same ground (overlap at or above 0.45) with values
  that share nothing with the claim's values.
- NOT IN SOURCES: a value is missing from the sources, or no source line
  supports the statement. Absence of a source is a verdict, never a pass.
- UNVERIFIABLE: the sentence carries no checkable elements. Opinions and
  predictions land here. They are labeled, never scored true or false.
- HELD: the Python strike and the shell strike disagree on a mechanical
  check. Hard coded rule: disagreement holds the claim for a human. Nobody
  resolves a held claim by judgment.

## Overall mark
- FAIL: any claim CONTRADICTED.
- HOLD: no contradictions, but any claim NOT IN SOURCES or HELD.
- PASS: everything else.

## Consistency (Pro)
Claims are grouped into fact families by content token overlap (Jaccard at
or above 0.3). A family whose values are identical across mentions is MOST
CONSISTENT. A family whose values move between mentions is MOST FLUCTUATED,
ranked by the number of distinct value sets. A text that cannot agree with
itself is flagged before any source is consulted.
