#!/usr/bin/env python3
"""Show the Sources: claim extraction (the Cut).

Reads a text file, splits it into sentences, and pulls out every checkable
claim: a sentence carrying numbers, dates, verbatim quotes, superlatives or
absolutes, or named entities. Emits claims.json (with a sha256 manifest),
plus the TSV evidence pack the shell strike consumes.

Usage: extract.py TEXT_FILE OUT_DIR
Standard library only. No network.
"""
import hashlib
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

MONTHS = {m: i + 1 for i, m in enumerate([
    "january", "february", "march", "april", "may", "june", "july",
    "august", "september", "october", "november", "december"])}
MONTH_RE = "|".join(m.capitalize() for m in MONTHS)
SUPERLATIVES = ["first", "only", "largest", "biggest", "smallest", "fastest",
                "slowest", "best", "worst", "most", "never", "always",
                "every", "leading", "record-breaking"]
NUM_RE = re.compile(r"\$?\d[\d,]*\.?\d*\s?(?:%|percent|billion|million|thousand)?", re.I)
DATE_RES = [
    re.compile(rf"\b({MONTH_RE})\s+(\d{{1,2}}),\s*(\d{{4}})\b"),
    re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"),
    re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b"),
]
QUOTE_RE = re.compile(r'"([^"\n]{8,})"')
ENTITY_RE = re.compile(r"\b([A-Z][a-z]+(?:\s+(?:[A-Z][a-z]+|of|the|de))+(?:\s+[A-Z][a-z]+)*)\b")


def norm_number(raw):
    n = raw.strip().lower().replace("$", "").replace("%", "")
    n = n.replace("percent", "").replace(",", "").strip()
    mult = Decimal(1)
    for suf, m in (("billion", Decimal(10) ** 9), ("million", Decimal(10) ** 6),
                   ("thousand", Decimal(10) ** 3)):
        if n.endswith(suf):
            n = n[: -len(suf)].strip()
            mult = m
            break
    try:
        d = Decimal(n) * mult
    except InvalidOperation:
        return n
    return format(d.normalize(), "f")


def mask_dates(text):
    """Blank out date spans so their digits are not double counted as numbers."""
    chars = list(text)
    for rx in DATE_RES:
        for m in rx.finditer(text):
            for i in range(m.start(), m.end()):
                chars[i] = " "
    return "".join(chars)


def find_dates(text):
    out = []
    for m in DATE_RES[0].finditer(text):
        out.append(f"{m.group(3)}-{MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}")
    for m in DATE_RES[1].finditer(text):
        out.append(f"{m.group(1)}-{m.group(2)}-{m.group(3)}")
    for m in DATE_RES[2].finditer(text):
        out.append(f"{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}")
    return out


def norm_quote(q):
    q = q.lower()
    q = re.sub(r"[^a-z0-9 ]+", " ", q)
    return re.sub(r"\s+", " ", q).strip()


def split_sentences(text):
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“])", text)
    return [p.strip() for p in parts if len(p.strip()) >= 12]


def main():
    text_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = text_path.read_text(encoding="utf-8")
    claims = []
    for sent in split_sentences(raw):
        numbers = [{"raw": m.group(0).strip(), "norm": norm_number(m.group(0))}
                   for m in NUM_RE.finditer(mask_dates(sent))]
        dates = find_dates(sent)
        quotes = QUOTE_RE.findall(sent)
        low = f" {sent.lower()} "
        supers = [w for w in SUPERLATIVES if f" {w} " in low or low.startswith(f"{w} ")]
        entities = sorted(set(ENTITY_RE.findall(sent)))
        if not (numbers or dates or quotes or supers or entities):
            continue
        cid = f"C{len(claims) + 1:02d}"
        claims.append({
            "id": cid, "text": sent, "numbers": numbers, "dates": dates,
            "quotes": quotes, "superlatives": supers, "entities": entities,
            "sha256": hashlib.sha256(sent.encode()).hexdigest(),
        })
    manifest = {
        "text_file": text_path.name,
        "text_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        "claims": {c["id"]: c["sha256"] for c in claims},
    }
    (out_dir / "claims.json").write_text(json.dumps(
        {"claims": claims, "manifest": manifest}, indent=1), encoding="utf-8")
    with (out_dir / "pack_numbers.tsv").open("w", encoding="utf-8") as f:
        for c in claims:
            for n in c["numbers"]:
                f.write(f"{c['id']}\t{n['norm']}\n")
            for d in c["dates"]:
                f.write(f"{c['id']}\t{d}\n")
    with (out_dir / "pack_quotes.tsv").open("w", encoding="utf-8") as f:
        for c in claims:
            for q in c["quotes"]:
                f.write(f"{c['id']}\t{norm_quote(q)}\n")
    print(f"extracted {len(claims)} claims")


if __name__ == "__main__":
    main()
