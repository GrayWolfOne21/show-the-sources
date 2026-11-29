#!/usr/bin/env python3
"""Show the Sources: source matching (the Python strike).

Decides every verdict by fixed rules over the extracted claims and the
supplied sources. No agent judgment enters here: same inputs, same verdicts.

Rules (DS-1.0):
- A quote that does not appear verbatim (normalized) in the sources is a
  misquote: CONTRADICTED.
- If the best matching source line talks about the same thing (token overlap
  at or above 0.45) and carries values, and none of the claim's values appear
  in that line, the source says otherwise: CONTRADICTED.
- A claim with no checkable elements is UNVERIFIABLE.
- All values found in the sources and overlap at or above 0.5: VERIFIED.
- Otherwise: NOT IN SOURCES.

Usage: check.py CLAIMS_JSON OUT_DIR SOURCE_FILE [SOURCE_FILE ...]
Also writes sources_numbers.txt and sources_norm.txt for the shell strike.
Standard library only. No network.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from extract import norm_number, find_dates, mask_dates, NUM_RE  # noqa: E402

STOP = set(("the a an and or of to in on for with by at from as is are was were "
            "be been it its this that these those he she they we you i his her "
            "their our your my an per each").split())
OVERLAP_VERIFIED = 0.5
OVERLAP_CONTRADICT = 0.45


def tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return set(w for w in words if len(w) > 2 and w not in STOP)


def norm_text(text):
    t = text.lower()
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def line_values(line):
    vals = [norm_number(m.group(0)) for m in NUM_RE.finditer(mask_dates(line))]
    vals += find_dates(line)
    return vals


def main():
    claims_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    source_paths = [Path(p) for p in sys.argv[3:]]
    data = json.loads(claims_path.read_text(encoding="utf-8"))
    claims = data["claims"]

    source_lines, source_numbers = [], set()
    for sp in source_paths:
        for line in sp.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if len(line) >= 8:
                source_lines.append(line)
                source_numbers.update(line_values(line))
    (out_dir / "sources_numbers.txt").write_text(
        "\n".join(sorted(source_numbers)) + "\n", encoding="utf-8")
    (out_dir / "sources_norm.txt").write_text(
        norm_text(" ".join(source_lines)) + "\n", encoding="utf-8")

    line_tokens = [tokens(l) for l in source_lines]
    line_vals = [set(line_values(l)) for l in source_lines]
    source_norm = norm_text(" ".join(source_lines))

    verdicts = []
    for c in claims:
        claim_vals = [n["norm"] for n in c["numbers"]] + c["dates"]
        missing = [v for v in claim_vals if v not in source_numbers]
        values_ok = (len(missing) == 0) if claim_vals else None
        quote_ok = None
        if c["quotes"]:
            quote_ok = all(norm_text(q) in source_norm for q in c["quotes"])
        ctoks = tokens(c["text"])
        best_i, best_ratio = -1, 0.0
        for i, lt in enumerate(line_tokens):
            if not ctoks:
                break
            ratio = len(ctoks & lt) / len(ctoks)
            if ratio > best_ratio:
                best_i, best_ratio = i, ratio
        evidence = source_lines[best_i] if best_i >= 0 else ""
        checkable = bool(claim_vals or c["quotes"] or c["superlatives"] or c["entities"])

        if quote_ok is False:
            verdict, why = "CONTRADICTED", "quote does not appear verbatim in the sources (misquote)"
        elif (best_ratio >= OVERLAP_CONTRADICT and claim_vals and best_i >= 0
              and line_vals[best_i] and not (set(claim_vals) & line_vals[best_i])):
            verdict, why = "CONTRADICTED", "closest source line covers the same ground with different values"
        elif not checkable:
            verdict, why = "UNVERIFIABLE", "no checkable elements (opinion or prediction)"
        elif values_ok is not False and best_ratio >= OVERLAP_VERIFIED:
            verdict, why = "VERIFIED", "values found and statement matches a source line"
        elif values_ok is False:
            verdict, why = "NOT IN SOURCES", f"values not found in sources: {', '.join(missing)}"
        elif best_ratio >= OVERLAP_VERIFIED:
            verdict, why = "VERIFIED", "statement matches a source line"
        else:
            verdict, why = "NOT IN SOURCES", "no source line supports this statement"
        verdicts.append({
            "id": c["id"], "text": c["text"], "verdict": verdict, "why": why,
            "evidence": evidence[:180], "overlap": round(best_ratio, 2),
            "values_ok": values_ok, "quote_ok": quote_ok,
            "missing": missing,
        })
    (out_dir / "verdicts.json").write_text(json.dumps(
        {"verdicts": verdicts}, indent=1), encoding="utf-8")
    counts = {}
    for v in verdicts:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    print("verdicts:", counts)


if __name__ == "__main__":
    main()
