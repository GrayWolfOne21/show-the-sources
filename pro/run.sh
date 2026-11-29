#!/usr/bin/env bash
# Show the Sources Pro: one command runs the whole Double Strike pipeline.
# Usage: bash run.sh TEXT_FILE SOURCE_FILE [SOURCE_FILE ...]
# Prints the Claim Receipt. Exit code: 0 PASS, 1 FAIL, 2 HOLD.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TEXT="$1"; shift
OUT="$(mktemp -d)"
python3 "$HERE/scripts/extract.py" "$TEXT" "$OUT" || exit 3
python3 "$HERE/scripts/check.py" "$OUT/claims.json" "$OUT" "$@" || exit 3
bash "$HERE/scripts/strike.sh" "$OUT" >/dev/null || exit 3
python3 "$HERE/scripts/consistency.py" "$OUT/claims.json" "$OUT" >/dev/null || exit 3
python3 "$HERE/scripts/receipt.py" "$OUT"
code=$?
echo "work dir: $OUT"
exit $code
