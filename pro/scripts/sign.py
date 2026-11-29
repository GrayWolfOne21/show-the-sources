#!/usr/bin/env python3
"""Show the Sources: sign the receipt (Pro).

A receipt is finished when a human signs it. Signing is allowed only on a
PASS receipt: a receipt carrying a contradiction, an unsupported claim, or a
held claim cannot be signed, because signing means a person stands behind
every verdict on it.

Usage: sign.py RECEIPT_TXT --name "Full Name"
Writes receipt-signed.txt beside the receipt.
Standard library only.
"""
import argparse
from datetime import date
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("receipt")
    ap.add_argument("--name", required=True)
    a = ap.parse_args()
    p = Path(a.receipt)
    text = p.read_text(encoding="utf-8")
    if "OVERALL: PASS" not in text:
        print("CANNOT SIGN: the receipt does not say PASS. "
              "A held or failed receipt is not finished work.")
        raise SystemExit(1)
    sealed = (text.rstrip() + f"\nsigned: {a.name} | {date.today().isoformat()}\n"
              "status: SIGNED\n")
    out = p.with_name("receipt-signed.txt")
    out.write_text(sealed, encoding="utf-8")
    print(sealed)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
