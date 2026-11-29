#!/usr/bin/env bash
# Show the Sources: the shell strike.
# An independent second implementation of the mechanical checks, built on
# grep alone. It re-verifies number/date presence and quote presence from
# the evidence pack, so a bug in the Python route cannot pass silently.
# Disagreement between the strikes marks the claim HELD (see receipt.py).
#
# Usage: strike.sh OUT_DIR
# Reads:  pack_numbers.tsv, pack_quotes.tsv, sources_numbers.txt, sources_norm.txt
# Writes: strike2.tsv  (claim_id <TAB> kind <TAB> 1|0)
set -u
cd "$1" || exit 1
: > strike2.tsv

if [ -s pack_numbers.tsv ]; then
  cut -f1 pack_numbers.tsv | sort -u | while read -r cid; do
    ok=1
    while IFS="$(printf '\t')" read -r c n; do
      [ "$c" = "$cid" ] || continue
      grep -Fxq -- "$n" sources_numbers.txt || ok=0
    done < pack_numbers.tsv
    printf '%s\tnumbers\t%s\n' "$cid" "$ok" >> strike2.tsv
  done
fi

if [ -s pack_quotes.tsv ]; then
  cut -f1 pack_quotes.tsv | sort -u | while read -r cid; do
    ok=1
    while IFS="$(printf '\t')" read -r c q; do
      [ "$c" = "$cid" ] || continue
      grep -Fq -- "$q" sources_norm.txt || ok=0
    done < pack_quotes.tsv
    printf '%s\tquotes\t%s\n' "$cid" "$ok" >> strike2.tsv
  done
fi
echo "shell strike done: $(wc -l < strike2.tsv) checks"
