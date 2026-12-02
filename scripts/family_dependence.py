"""Dependence between model families, computed from the published run records.

1. Agreement of each pair of families (one program per family) on the four problem sets.
2. On the two sets with two programs per family: how often a wrong value of a first program
   is repeated by the second program of the same family and by a program of another family.

Reads artifacts/v2 only. Usage: python scripts/family_dependence.py [--out DIR]
"""
import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from score_eval import round_aware, to_num  # noqa: E402
from e3_calibrate import label_match  # noqa: E402

A2 = os.path.join(HERE, "..", "artifacts", "v2")
PROGRAM = {"A": "A-direct", "B": "B-structured", "C": "C-direct"}
ROUND_AWARE = {"optmath_295", "optmath_200", "optmath_295_k2"}
GROUPS = [("OptMATH", ["optmath_295", "optmath_200"]), ("NANO-CO", ["nanoco_150", "nanoco_95"])]
TWO_PROGRAM_SETS = ["optmath_295_k2", "nanoco_95_k2"]


def labels(name):
    with open(os.path.join(A2, name, "problems.csv"), newline="") as f:
        return {r["sample_id"]: r["label"] for r in csv.DictReader(f)}


def values(name, sid):
    """Objective value of each program at the stated instance, None unless solved to optimality."""
    path = os.path.join(A2, name, "runs", sid, "verdict_full.json")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        d = json.load(f)
    out = {}
    for key, obj in (d.get("objectives") or {}).items():
        status = (d.get("statuses") or {}).get(key, [None])
        ok = obj and obj[0] is not None and status and status[0] == "optimal"
        out[key] = obj[0] if ok else None
    return out


def matches(name, value, label):
    if value is None:
        return False
    if name in ROUND_AWARE:
        return bool(round_aware(float(value), to_num(label), label))
    return bool(label_match(value, label))


def agree(a, b):
    return a is not None and b is not None and abs(a - b) <= 1e-4 * max(1, abs(a), abs(b))


def pair_table():
    rows = []
    for a, b in [("A", "B"), ("A", "C"), ("B", "C")]:
        for group, sets in GROUPS:
            n = k = miss = 0
            for name in sets:
                lab = labels(name)
                for sid in lab:
                    n += 1
                    v = values(name, sid)
                    x, y = v.get(PROGRAM[a]), v.get(PROGRAM[b])
                    if not agree(x, y):
                        continue
                    k += 1
                    miss += not matches(name, x, lab[sid])
            p = 1 - miss / k
            rows.append({"families": a + b, "benchmark": group, "problems": n, "agreements": k,
                         "coverage": round(k / n, 4), "label_misses": miss, "precision": round(p, 4),
                         "precision_se": round(math.sqrt(p * (1 - p) / k), 4)})
    return rows


def second_program_table():
    rows = []
    for f in "ABC":
        cases = same = cross = comparisons = 0
        for name in TWO_PROGRAM_SETS:
            lab = labels(name)
            for sid in lab:
                v = values(name, sid)
                first = v.get(PROGRAM[f])
                if first is None or matches(name, first, lab[sid]):
                    continue
                others = [v.get(PROGRAM[g] + suffix) for g in "ABC" if g != f for suffix in ("", "-2")]
                if not any(matches(name, o, lab[sid]) for o in others):
                    continue
                cases += 1
                same += agree(first, v.get(PROGRAM[f] + "-2"))
                for g in "ABC":
                    if g != f:
                        comparisons += 1
                        cross += agree(first, v.get(PROGRAM[g]))
        rows.append({"family": f, "cases": cases, "repeated_by_second_program_of_same_family": same,
                     "comparisons_with_other_families": comparisons, "repeated_by_program_of_other_family": cross})
    return rows


def write(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="directory for pairs.csv and second_programs.csv")
    args = ap.parse_args()
    pairs, second = pair_table(), second_program_table()
    print("Pairs of families (one program per family)")
    for r in pairs:
        print(f"  {r['families']}  {r['benchmark']:8s} agreements {r['agreements']:4d} of {r['problems']}"
              f"  coverage {r['coverage']:.3f}  precision {r['precision']:.3f} +- {r['precision_se']:.3f}")
    print("Wrong value of a first program while a program of another family matches the label")
    for r in second:
        print(f"  family {r['family']}: {r['cases']} cases; second program of the same family repeats the value in "
              f"{r['repeated_by_second_program_of_same_family']}; a program of another family in "
              f"{r['repeated_by_program_of_other_family']} of {r['comparisons_with_other_families']} comparisons")
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        write(pairs, os.path.join(args.out, "pairs.csv"))
        write(second, os.path.join(args.out, "second_programs.csv"))


if __name__ == "__main__":
    main()
