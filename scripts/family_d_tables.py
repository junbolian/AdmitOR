"""Tables of the fourth model family (D) on the four problem sets.

Reads artifacts/v2 only: the records of families A, B and C (artifacts/v2/<set>: problems.csv, workorder.jsonl,
verdicts.jsonl, judges.csv, runs/<id>/verdict_full.json and verification_<B,C>.json), the audit classes
(artifacts/v2/audit/audit_classes.csv), Table 1 (artifacts/v2/tables/t1_rules.csv, for a check), and the results of
family D (artifacts/v2/family_d/<set>/runs/<id>/D-direct.result.json).

Agreement: scripts/rerun_verdicts.py close (|a-b| <= 1e-4 max(1,|a|,|b|)). Scoring: scripts/score_eval.py round_aware for
the OptMATH sets, scripts/e3_calibrate.py label_match for the NANO-CO sets, as scripts/paper_tables.py match().
A value of family A, B or C is instance 0 of verdict_full.json (as single_X of Table 1); a value of family D is the value
its final program returns at the stated instance. A combination certifies when every named family has a value and every
pair agrees. Value of a certificate: the stored judge value of panel_base_3of3 (ABC) or, for a combination with D and at
least two of A, B, C, the stored panel_base_3of3 or panel_base_2of3 value of that problem; when the problem has neither
(two agreeing pairs without a triple), the value of the first of A, B, C in the combination. Audit class: the class of
audit_classes.csv for that problem, used for a combination with at least two of A, B, C whose value agrees with the
audited certified value. Withdrawal: family B or C raises flag_any (parsed replies only), as in Table 1.

Outputs: d1_single, d2_combinations, d3_pairs, d4_class_m, d5_data_errors (.csv and .md), by default in
artifacts/v2/family_d/tables. Built-in checks: the rows of A, B and C equal Table 1 and the audit; every label miss of a
combination with family D has an audit class. The script exits with an error if a check fails.

Usage: python scripts/family_d_tables.py [--out DIR]
"""
import argparse
import collections
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from rerun_verdicts import close  # noqa: E402
from score_eval import round_aware, to_num  # noqa: E402
from e3_calibrate import label_match  # noqa: E402

V2 = os.path.join(HERE, "..", "artifacts", "v2")
FD = os.path.join(V2, "family_d")
# set folder, key of audit_classes.csv, benchmark
SETS = [("optmath_295", "stream", "OptMATH"), ("optmath_200", "confirm", "OptMATH"),
        ("nanoco_150", "calibration", "NANO-CO"), ("nanoco_95", "heldout", "NANO-CO")]
RULER = {"OptMATH": "round_aware", "NANO-CO": "label_match"}
CAND = {"A": "A-direct", "B": "B-structured", "C": "C-direct"}
CLS = "DEMPBTU"
COMBOS = ["ABC", "ABD", "ACD", "BCD", "ABCD"]
PAIRS = ["AB", "AC", "AD", "BC", "BD", "CD"]
SCOPES = [s[0] for s in SETS] + ["OptMATH", "NANO-CO", "all"]
T1_SET = {"optmath_295": "stream (OptMATH-295)", "optmath_200": "confirm (OptMATH-200)",
          "nanoco_150": "calibration (NANO-CO-150)", "nanoco_95": "heldout (NANO-CO-95)"}


def rcsv(p):
    with open(p, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def jl(p):
    with open(p, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def jload(p):
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def load():
    audit = {(r["set"], r["sample_id"]): (r["class"], r["agreement"]) for r in rcsv(os.path.join(V2, "audit", "audit_classes.csv"))}
    problems = []
    for name, akey, bench in SETS:
        lab = {r["sample_id"]: r["label"] for r in rcsv(os.path.join(V2, name, "problems.csv"))}
        qs = {r["sample_id"]: r["question"] for r in jl(os.path.join(V2, name, "workorder.jsonl"))}
        judge = collections.defaultdict(dict)
        for r in rcsv(os.path.join(V2, name, "judges.csv")):
            if r["decision"] == "ACCEPT" and r["clique_value"] != "":
                judge[r["rule"]][r["sample_id"]] = float(r["clique_value"])
        for sid in [r["sample_id"] for r in jl(os.path.join(V2, name, "verdicts.jsonl"))]:
            vf = jload(os.path.join(V2, name, "runs", sid, "verdict_full.json")) or {}
            val = {}
            for f, c in CAND.items():
                o = (vf.get("objectives") or {}).get(c)
                val[f] = float(o[0]) if isinstance(o, list) and o and o[0] is not None else None
            res = jload(os.path.join(FD, name, "runs", sid, "D-direct.result.json"))
            val["D"] = float(res["value"]) if res and res.get("value") is not None else None
            flags = {}
            for f in "BC":
                r = jload(os.path.join(V2, name, "runs", sid, "verification_%s.json" % f))
                flags[f] = bool(r and r.get("status") == "ok" and r.get("flag_any"))
            problems.append(dict(set=name, bench=bench, sid=sid, label=lab[sid], q=qs[sid], val=val, flags=flags, res=res,
                                 j3=judge["panel_base_3of3"].get(sid), j2=judge["panel_base_2of3"].get(sid), cls=audit.get((akey, sid))))
    return problems


def match(p, v):
    if v is None:
        return False
    if RULER[p["bench"]] == "round_aware":
        return bool(round_aware(to_num(v), to_num(p["label"]), p["label"]))
    return bool(label_match(v, p["label"]))


def in_scope(p, scope):
    return scope == "all" or p["set"] == scope or p["bench"] == scope


def certify(p, fams):
    vs = [p["val"][f] for f in fams]
    if any(v is None for v in vs):
        return None
    if not all(close(a, b) for i, a in enumerate(vs) for b in vs[i + 1:]):
        return None
    abc = [f for f in fams if f in "ABC"]
    if fams == "ABC":
        return p["j3"] if p["j3"] is not None else vs[0]
    if len(abc) >= 2:
        j = p["j3"] if p["j3"] is not None else p["j2"]
        if j is not None and close(j, p["val"][abc[0]]):
            return j
        return p["val"][abc[0]]
    return p["val"][fams[0]]


def audited_value(p):
    if not p["cls"]:
        return None
    return p["j3"] if p["cls"][1] == "three" else p["j2"]


def klass(p, fams, v):
    """Audit class of a certificate of fams with value v; None when no class applies."""
    if not p["cls"] or sum(f in "ABC" for f in fams) < 2:
        return None
    av = audited_value(p)
    return p["cls"][0] if av is not None and close(av, v) else None


def se(k, n):
    return math.sqrt((k / n) * (1 - k / n) / n) if n else None


def f4(x):
    return "" if x is None else "%.4f" % x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(FD, "tables"), help="directory for the tables (default artifacts/v2/family_d/tables)")
    out = ap.parse_args().out
    os.makedirs(out, exist_ok=True)
    P = load()
    checks = []

    def write(name, header, rows, caption):
        with open(os.path.join(out, name + ".csv"), "w", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)
        md = [caption, "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + \
             ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
        with open(os.path.join(out, name + ".md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(md) + "\n")

    def check(name, ok, detail):
        checks.append(ok)
        print("check %s: %s (%s)" % (name, "PASS" if ok else "FAIL", detail))

    # d1 single families
    t1 = {(r["set"], r["rule"]): r for r in rcsv(os.path.join(V2, "tables", "t1_rules.csv"))}
    rows, ok1 = [], True
    for scope in SCOPES:
        ps = [p for p in P if in_scope(p, scope)]
        for f in "ABCD":
            n = sum(p["val"][f] is not None for p in ps)
            m = sum(match(p, p["val"][f]) for p in ps)
            rows.append([scope, f, len(ps), n, f4(n / len(ps)), m, n - m, f4(m / n if n else None), f4(se(m, n))])
            if f in "ABC" and scope in T1_SET:
                r = t1[(T1_SET[scope], "single_" + f)]
                ok1 &= (int(r["certificates"]), int(r["label_matches"])) == (n, m)
    write("d1_single", ["scope", "family", "problems", "values_returned", "coverage", "label_matches", "label_misses", "precision",
                        "precision_se"], rows,
          "Table d1. Single families: values returned at the stated instance, coverage, label matches and precision (binomial "
          "standard error). Families A, B and C are recomputed from their run records; family D is the fourth family.")
    check("d1 (A, B, C equal the single-family rows of t1_rules.csv)", ok1, "certificates and label matches per set")

    # d2 combinations
    h2 = ["scope", "combination", "problems", "certificates", "coverage", "label_misses", "precision", "precision_se"] + \
         ["class_" + c for c in CLS] + \
         ["unclassified", "data_errors_D_E", "class_M", "kept_after_B_or_C", "misses_kept", "precision_kept", "precision_kept_se"] + \
         ["kept_class_" + c for c in CLS] + ["kept_data_errors_D_E"]
    rows, d2, uncl = [], {}, []
    for scope in SCOPES:
        ps = [p for p in P if in_scope(p, scope)]
        for fams in COMBOS:
            certs = [(p, certify(p, fams)) for p in ps]
            certs = [(p, v) for p, v in certs if v is not None]
            miss = [(p, v) for p, v in certs if not match(p, v)]
            cl = collections.Counter(klass(p, fams, v) or "unclassified" for p, v in miss)
            kept = [(p, v) for p, v in certs if not (p["flags"]["B"] or p["flags"]["C"])]
            kmiss = [(p, v) for p, v in kept if not match(p, v)]
            kcl = collections.Counter(klass(p, fams, v) or "unclassified" for p, v in kmiss)
            n, m = len(certs), len(miss)
            nk, mk = len(kept), len(kmiss)
            d2[(scope, fams)] = dict(n=n, m=m, de=cl["D"] + cl["E"], nk=nk, mk=mk)
            rows.append([scope, fams, len(ps), n, f4(n / len(ps)), m, f4((n - m) / n if n else None), f4(se(n - m, n))] +
                        [cl.get(c, 0) for c in CLS] +
                        [cl.get("unclassified", 0), cl["D"] + cl["E"], cl["M"], nk, mk, f4((nk - mk) / nk if nk else None),
                         f4(se(nk - mk, nk))] + [kcl.get(c, 0) for c in CLS] + [kcl["D"] + kcl["E"]])
            if scope == "all" and "D" in fams:
                for p, v in miss:
                    if klass(p, fams, v) is None:
                        uncl.append((fams, p["set"], p["sid"], "label miss without an audit class"))
                for p, v in certs:
                    av = audited_value(p)
                    if av is not None and sum(f in "ABC" for f in fams) >= 2 and not close(av, v) and not match(p, v):
                        uncl.append((fams, p["set"], p["sid"], "agreed value differs from the audited certified value"))
    write("d2_combinations", h2, rows,
          "Table d2. Combinations of families: a certificate requires a value from every named family and pairwise agreement "
          "(|a-b| <= 1e-4 max(1,|a|,|b|)) at the stated instance. Misses per audit class (classes of audit_classes.csv); "
          "data errors are classes D and E. `kept`: after withdrawal when family B or C raises flag_any in the data verification.")
    a = d2[("all", "ABC")]
    check("d2 ABC", (a["n"], a["m"], a["de"], a["nk"], a["mk"]) == (587, 63, 30, 516, 32),
          "certificates %d, misses %d, data errors %d; after verification %d and %d (expected 587, 63, 30; 516, 32)"
          % (a["n"], a["m"], a["de"], a["nk"], a["mk"]))
    check("no unclassified miss", not uncl, "%d entries%s" % (len(uncl), "".join("; %s %s %s: %s" % u for u in uncl)))

    # d3 pairs
    rows, ok3 = [], True
    h3 = ["scope", "pair", "problems", "agreements", "coverage", "label_misses", "precision", "precision_se"] + \
         ["class_" + c for c in CLS] + ["unclassified"]
    for scope in SCOPES:
        ps = [p for p in P if in_scope(p, scope)]
        for fams in PAIRS:
            certs = [(p, certify(p, fams)) for p in ps]
            certs = [(p, v) for p, v in certs if v is not None]
            miss = [(p, v) for p, v in certs if not match(p, v)]
            cl = collections.Counter(klass(p, fams, v) or "unclassified" for p, v in miss)
            n, m = len(certs), len(miss)
            rows.append([scope, fams, len(ps), n, f4(n / len(ps)), m, f4((n - m) / n if n else None), f4(se(n - m, n))] +
                        [cl.get(c, 0) for c in CLS] + [cl.get("unclassified", 0)])
            if scope == "all" and fams in ("AB", "AC", "BC"):
                ok3 &= (n, m) == {"AB": (595, 65), "AC": (599, 69), "BC": (677, 85)}[fams]
    write("d3_pairs", h3, rows,
          "Table d3. Pairs of families: problems on which the two agree at the stated instance, label misses and precision; "
          "misses per audit class where the pair includes two of A, B, C and its value is the audited certified value, "
          "otherwise unclassified.")
    pr = {r[1]: (r[3], r[5]) for r in rows if r[0] == "all"}
    check("d3 AB, AC, BC over all problems", ok3, "AB %s, AC %s, BC %s (agreements, misses; expected 595/65, 599/69, 677/85)"
          % (pr["AB"], pr["AC"], pr["BC"]))

    # d4 class M
    rows = []
    for p in P:
        if p["cls"] and p["cls"][0] == "M":
            wrong = audited_value(p)
            agree = [f for f in "ABCD" if p["val"][f] is not None and wrong is not None and close(p["val"][f], wrong)]
            rows.append([p["set"], p["sid"], p["label"]] + [repr(p["val"][f]) if p["val"][f] is not None else "" for f in "ABCD"] +
                        [repr(wrong), " ".join(agree), "yes" if match(p, p["val"]["D"]) else "no"])
    write("d4_class_m", ["set", "problem", "label", "value_A", "value_B", "value_C", "value_D", "certified_wrong_value",
                         "families_with_the_wrong_value", "D_matches_label"], rows,
          "Table d4. The class-M problems (agreeing programs share a modeling error; two-family certificates of A, B, C): values "
          "of the four families at the stated instance and which families return the wrong agreed value.")

    # d5 data errors
    rows = []
    for p in P:
        if p["cls"] and p["cls"][0] in "DE":
            cv = audited_value(p)
            vd = p["val"]["D"]
            rows.append([p["set"], p["sid"], p["cls"][0], p["cls"][1], repr(cv), repr(vd) if vd is not None else "",
                         "yes" if (vd is not None and cv is not None and close(vd, cv)) else "no", p["flags"]["B"], p["flags"]["C"]])
    write("d5_data_errors", ["set", "problem", "class", "agreement", "certified_value", "value_D", "D_agrees_with_certified", "flag_B",
                             "flag_C"], rows,
          "Table d5. Certificates of A, B, C with a data error (classes D and E; three-family and two-family-only agreement): "
          "whether family D returns the certified value.")
    check("d5 count", len(rows) == 40 and sum(r[3] == "three" for r in rows) == 30,
          "%d certificates, %d three-family" % (len(rows), sum(r[3] == "three" for r in rows)))

    print("problems: %d, with a result of family D: %d; tables written to %s" % (len(P), sum(p["res"] is not None for p in P), os.path.normpath(out)))
    if not all(checks):
        sys.exit("a check failed")


if __name__ == "__main__":
    main()
