#!/usr/bin/env python3
"""Show the Sources: the consistency pass (Pro).

Groups claims into fact families by content-token overlap (Jaccard at or
above 0.3, union-find). Inside a family, the values (numbers and dates) are
compared across mentions:
- identical values every time: MOST CONSISTENT
- values that move between mentions: MOST FLUCTUATED, ranked by how many
  distinct value sets the family carries

Usage: consistency.py CLAIMS_JSON OUT_DIR
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

STOP = set(("the a an and or of to in on for with by at from as is are was were "
            "be been it its this that these those he she they we you i his her "
            "their our your my per each").split())
JACCARD = 0.3


def tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return set(w for w in words if len(w) > 2 and w not in STOP)


def main():
    claims_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    claims = json.loads(claims_path.read_text(encoding="utf-8"))["claims"]
    n = len(claims)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    toks = [tokens(c["text"]) for c in claims]
    for i in range(n):
        for j in range(i + 1, n):
            union = toks[i] | toks[j]
            if union and len(toks[i] & toks[j]) / len(union) >= JACCARD:
                parent[find(i)] = find(j)
    families = {}
    for i in range(n):
        families.setdefault(find(i), []).append(i)

    consistent, fluctuated = [], []
    for members in families.values():
        if len(members) < 2:
            continue
        value_sets = []
        for i in members:
            c = claims[i]
            vals = tuple(sorted([x["norm"] for x in c["numbers"]] + c["dates"]))
            value_sets.append(vals)
        distinct = sorted(set(value_sets))
        rep = min((claims[i]["text"] for i in members), key=len)
        if len(distinct) == 1:
            consistent.append({"fact": rep, "mentions": len(members),
                               "values": list(distinct[0])})
        else:
            fluctuated.append({"fact": rep, "mentions": len(members),
                               "distinct_values": [list(d) for d in distinct],
                               "spread": len(distinct)})
    consistent.sort(key=lambda x: -x["mentions"])
    fluctuated.sort(key=lambda x: (-x["spread"], -x["mentions"]))
    (out_dir / "consistency.json").write_text(json.dumps(
        {"most_consistent": consistent, "most_fluctuated": fluctuated},
        indent=1), encoding="utf-8")
    print(f"families: {len(consistent)} consistent, {len(fluctuated)} fluctuated")


if __name__ == "__main__":
    main()
