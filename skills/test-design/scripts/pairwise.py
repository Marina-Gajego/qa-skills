#!/usr/bin/env python3
"""Generate an all-pairs (pairwise) combination set. Standard library only, read-only.

Usage:
    python3 -I pairwise.py params.json [--markdown]

params.json:
{
  "parameters": {"browser": ["Chrome", "Firefox", "Safari"],
                 "role": ["admin", "customer"],
                 "payment": ["pix", "card", "boleto"]},
  "exclude": [{"browser": "Safari", "payment": "boleto"}],     # optional: incompatible pairs/combos
  "require": [{"browser": "Chrome", "role": "admin", "payment": "pix"}]  # optional: rows that must exist
}

An "exclude" entry forbids any row containing all of its parameter-values.
Output: the rows (JSON, or a Markdown table with --markdown) and a coverage line.
Greedy algorithm: not always the minimum set, but every coverable pair is covered.
"""
import itertools
import json
import sys


def violates(row, excludes):
    return any(all(row.get(k) == v for k, v in ex.items()) for ex in excludes)


def pairs_of(row, names):
    out = set()
    for a, b in itertools.combinations(names, 2):
        if a in row and b in row:
            out.add(((a, row[a]), (b, row[b])))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    with open(args[0], encoding="utf-8") as f:
        spec = json.load(f)
    params = spec["parameters"]
    names = list(params)
    excludes = spec.get("exclude", [])
    requires = spec.get("require", [])

    # every pair that can appear in at least one valid full row
    uncovered = set()
    for a, b in itertools.combinations(names, 2):
        for va in params[a]:
            for vb in params[b]:
                if not violates({a: va, b: vb}, excludes):
                    uncovered.add(((a, va), (b, vb)))
    total = len(uncovered)

    rows = []
    for req in requires:
        row = dict(req)
        if violates(row, excludes):
            print(f"warning: required row {req} matches an exclude rule", file=sys.stderr)
        rows.append(row)
        uncovered -= pairs_of(row, names)

    while uncovered:
        # seed with an uncovered pair, then fill the other parameters greedily
        (a, va), (b, vb) = sorted(uncovered)[0]
        row = {a: va, b: vb}
        for name in names:
            if name in row:
                continue
            best, best_gain = None, -1
            for v in params[name]:
                cand = dict(row, **{name: v})
                if violates(cand, excludes):
                    continue
                gain = len(pairs_of(cand, names) & uncovered)
                if gain > best_gain:
                    best, best_gain = v, gain
            if best is None:
                break
            row[name] = best
        if len(row) < len(names) or violates(row, excludes):
            # cannot complete this seed into a valid row: drop the pair as infeasible
            uncovered.discard(((a, va), (b, vb)))
            total -= 1
            continue
        rows.append(row)
        uncovered -= pairs_of(row, names)

    if "--markdown" in sys.argv:
        print("| # | " + " | ".join(names) + " |")
        print("|---|" + "---|" * len(names))
        for i, r in enumerate(rows, 1):
            print(f"| {i} | " + " | ".join(str(r.get(n, "")) for n in names) + " |")
    else:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    print(f"\n{len(rows)} rows cover {total} coverable pairs "
          f"(all combinations would be {len(list(itertools.product(*params.values())))}).")


if __name__ == "__main__":
    main()
