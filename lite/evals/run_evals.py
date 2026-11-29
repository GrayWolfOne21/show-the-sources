#!/usr/bin/env python3
"""Show the Sources: planted error eval suite.

Runs the real pipeline on the example fixtures and asserts the machine
catches what was planted:
- clean.txt: overall PASS, at least 3 VERIFIED, no CONTRADICTED.
- dirty.txt: overall FAIL, at least 2 CONTRADICTED (wrong date, misquote),
  at least 1 NOT IN SOURCES (invented superlative).
Exits non-zero on the first failed assertion.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "examples"


def run_pipeline(text, *sources):
    out = Path(tempfile.mkdtemp())
    def run(*args):
        return subprocess.run([str(a) for a in args], capture_output=True, text=True)
    r = run(sys.executable, ROOT / "scripts/extract.py", text, out)
    assert r.returncode == 0, r.stderr
    r = run(sys.executable, ROOT / "scripts/check.py", out / "claims.json", out, *sources)
    assert r.returncode == 0, r.stderr
    r = run("bash", ROOT / "scripts/strike.sh", out)
    assert r.returncode == 0, r.stderr
    r = run(sys.executable, ROOT / "scripts/receipt.py", out)
    verdicts = {v["id"]: v for v in json.loads((out / "verdicts.json").read_text())["verdicts"]}
    receipt = (out / "receipt.txt").read_text()
    cons = {"most_consistent": [], "most_fluctuated": []}
    return r.returncode, verdicts, receipt, cons, out


def by_text(verdicts, fragment):
    return [v for v in verdicts.values() if fragment in v["text"]]


def main():
    code, v, receipt, cons, out = run_pipeline(EX / "clean.txt", EX / "source.txt")
    assert code == 0, f"clean: expected PASS exit 0, got {code}\n{receipt}"
    assert sum(1 for x in v.values() if x["verdict"] == "VERIFIED") >= 3, receipt
    assert not any(x["verdict"] == "CONTRADICTED" for x in v.values()), receipt
    print("clean.txt: PASS, verified claims confirmed")

    code, v, receipt, cons, out_dirty = run_pipeline(EX / "dirty.txt", EX / "source.txt")
    assert code == 1, f"dirty: expected FAIL exit 1, got {code}\n{receipt}"
    assert by_text(v, "March 9")[0]["verdict"] == "CONTRADICTED", receipt
    assert by_text(v, "twelve hours")[0]["verdict"] == "CONTRADICTED", receipt
    assert by_text(v, "largest bakery")[0]["verdict"] == "NOT IN SOURCES", receipt
    print("dirty.txt: FAIL, wrong date + misquote contradicted, superlative unsupported")

    print("Lite evals: consistency and signing are Pro features, not asserted here")

    print("ALL EVALS PASSED")


if __name__ == "__main__":
    main()
