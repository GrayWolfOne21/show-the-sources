#!/usr/bin/env python3
"""Show the Sources: the Claim Receipt.

Applies the Double Strike disagreement rule, computes the overall mark by
fixed rules, and prints the receipt. The disagreement rule is hard coded:
where the Python strike and the shell strike disagree on a mechanical check,
the claim is HELD. No one resolves a held claim by judgment; a human clears
it or it stays held.

Overall mark: FAIL if any claim is CONTRADICTED; else HOLD if any claim is
NOT IN SOURCES or HELD; else PASS.
Exit code: PASS 0, FAIL 1, HOLD 2.

Usage: receipt.py OUT_DIR
Standard library only.
"""
import json
import sys
from datetime import date
from pathlib import Path

RULES_VERSION = "DS-1.0"


def main():
    out_dir = Path(sys.argv[1])
    verdicts = json.loads((out_dir / "verdicts.json").read_text(encoding="utf-8"))["verdicts"]
    claims_data = json.loads((out_dir / "claims.json").read_text(encoding="utf-8"))
    manifest = claims_data["manifest"]

    strike2 = {}
    s2 = out_dir / "strike2.tsv"
    if s2.exists():
        for line in s2.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                strike2[(parts[0], parts[1])] = (parts[2] == "1")

    held = []
    for v in verdicts:
        disagree = False
        if v["values_ok"] is not None and ("numbers" in {(k[1]) for k in strike2 if k[0] == v["id"]}):
            if strike2.get((v["id"], "numbers")) != v["values_ok"]:
                disagree = True
        if v["quote_ok"] is not None and (v["id"], "quotes") in strike2:
            if strike2[(v["id"], "quotes")] != v["quote_ok"]:
                disagree = True
        if disagree:
            v["verdict"] = "HELD"
            v["why"] = "the two strikes disagree on a mechanical check; held for a human"
            held.append(v["id"])

    counts = {}
    for v in verdicts:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    if counts.get("CONTRADICTED"):
        overall = "FAIL"
    elif counts.get("NOT IN SOURCES") or counts.get("HELD"):
        overall = "HOLD"
    else:
        overall = "PASS"

    lines = []
    lines.append("CLAIM RECEIPT: Show the Sources")
    lines.append(f"date: {date.today().isoformat()} | rules: {RULES_VERSION} | double strike: python + shell")
    lines.append(f"text sha256: {manifest['text_sha256'][:16]}... | claims: {len(verdicts)}")
    lines.append("counts: " + ", ".join(f"{k} {counts[k]}" for k in
                 ["VERIFIED", "CONTRADICTED", "NOT IN SOURCES", "UNVERIFIABLE", "HELD"] if k in counts))
    lines.append("")
    for v in verdicts:
        lines.append(f"[{v['id']}] {v['verdict']}: {v['text']}")
        lines.append(f"      why: {v['why']}")
        if v["evidence"]:
            lines.append(f"      source: {v['evidence']}")
    cons_path = out_dir / "consistency.json"
    if cons_path.exists():
        cons = json.loads(cons_path.read_text(encoding="utf-8"))
        lines.append("")
        lines.append("MOST CONSISTENT (stated the same way every time):")
        if cons["most_consistent"]:
            for e in cons["most_consistent"]:
                lines.append(f"  - {e['fact']} (mentions: {e['mentions']}, values: {', '.join(e['values']) or 'none'})")
        else:
            lines.append("  - none")
        lines.append("MOST FLUCTUATED (values move between mentions; red flags first):")
        if cons["most_fluctuated"]:
            for e in cons["most_fluctuated"]:
                vals = " vs ".join(", ".join(d) or "none" for d in e["distinct_values"])
                lines.append(f"  - {e['fact']} (mentions: {e['mentions']}, values: {vals})")
        else:
            lines.append("  - none")
    lines.append("")
    lines.append(f"OVERALL: {overall}")
    text = "\n".join(lines)
    (out_dir / "receipt.txt").write_text(text + "\n", encoding="utf-8")
    print(text)
    sys.exit({"PASS": 0, "FAIL": 1, "HOLD": 2}[overall])


if __name__ == "__main__":
    main()
