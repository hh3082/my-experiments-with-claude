#!/usr/bin/env python3
# Copyright (c) 2026 Harsha Honnappa
# SPDX-License-Identifier: MIT (see LICENSE at the top of the skills folder)
"""Score a language-model reader against reference labels, and compare readers.

A reader turns each free-text entry into a record of labelled fields. This
script reports, for each reader, the fraction of entries with every field right
and the accuracy field by field, with a 95% Wilson interval, and the confusion
pairs that account for most errors. Use it to compare model sizes, prompts,
fine-tuned versions or quantizations on the same blind set, or to compare two
independent labellings of a blind set.

    python3 score_reader.py reference.jsonl reader_a.jsonl [reader_b.jsonl ...]
    python3 score_reader.py --fields state,action ref.jsonl reader.jsonl
    python3 score_reader.py --ignore entry,source ref.jsonl reader.jsonl

Each file holds one JSON object per line with an "id" and the labelled fields,
for instance {"id": 17, "state": "degraded", "action": "run", "cost": 450}.
The scored fields are those named by --fields, or else every key of the
reference records except "id" and the keys named by --ignore (default: entry,
text, note). Ids are compared as strings. An id missing from a reader's file
counts as wrong on every field. Numeric fields match within a relative
tolerance of 1e-6, and list-valued fields match as sets.

With a small blind set the interval is wide: at 32 right out of 40 the 95%
interval runs from about 65% to 90%. Choose the size of the set for the
precision the decision needs.
"""
import argparse
import collections
import json
import math

def load(path):
    out = {}
    with open(path) as fh:
        for n, line in enumerate(fh, 1):
            if line.strip():
                r = json.loads(line)
                if "id" not in r:
                    raise SystemExit(f"{path}:{n}: record has no 'id'")
                out[str(r["id"])] = r
    return out


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-9)
    if isinstance(a, list) and isinstance(b, list):
        return sorted(map(json.dumps, a)) == sorted(map(json.dumps, b))
    return a == b


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def score(ref, got, fields):
    full, per, conf = 0, collections.Counter(), collections.Counter()
    for i, r in ref.items():
        g = got.get(i)
        # A field absent from a record means null; an absent record is wrong on every field.
        right = [f for f in fields if g is not None and same(r.get(f), g.get(f))]
        per.update(right)
        full += len(right) == len(fields)
        for f in fields:
            if f not in right:
                shown = "(no record)" if g is None else g.get(f)
                conf[(f, json.dumps(r.get(f)), json.dumps(shown))] += 1
    return full, per, conf


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reference")
    ap.add_argument("readers", nargs="+")
    ap.add_argument("--fields", help="comma-separated fields to score")
    ap.add_argument("--ignore", default="entry,text,note", help="comma-separated keys that are not labels")
    a = ap.parse_args()

    ref = load(a.reference)
    if a.fields:
        fields = a.fields.split(",")
    else:
        skip = {"id", *a.ignore.split(",")}
        fields = sorted({k for r in ref.values() for k in r if k not in skip})
    n = len(ref)
    print(f"{n} reference entries; scoring fields: {', '.join(fields)}")
    for path in a.readers:
        got = load(path)
        absent = [i for i in ref if i not in got]
        extra = [i for i in got if i not in ref]
        full, per, conf = score(ref, got, fields)
        lo, hi = wilson(full, n)
        print(f"\n{path}: all fields right on {full}/{n} entries "
              f"({full / n:.1%}, 95% interval {lo:.1%} to {hi:.1%})")
        if absent:
            print(f"  {len(absent)} reference ids have no record here (counted wrong): {', '.join(absent[:10])}")
        if extra:
            print(f"  {len(extra)} ids are not in the reference (ignored): {', '.join(extra[:10])}")
        for f in fields:
            plo, phi = wilson(per[f], n)
            print(f"  {f:16s} {per[f]}/{n}  ({per[f] / n:.1%}, {plo:.0%} to {phi:.0%})")
        for (f, want, gotv), c in conf.most_common(5):
            print(f"  most common error: {f} {want} read as {gotv} ({c}x)")


if __name__ == "__main__":
    main()
