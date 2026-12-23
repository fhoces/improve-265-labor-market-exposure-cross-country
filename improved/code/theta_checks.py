"""Compare the two theta files with the statistics the paper prints for its own index, and pick one.

Rule, fixed before the files were built: a file passes C1 when the two named occupations are at the two ends and the
lowest, highest and median values equal the printed ones at two decimals. Among the files that pass, the one with the
smallest mean distance on Table A.3 (C2) is used. If none passes, the script stops.
None passes. The project lead ruled on 23 December 2026, before any employment share was computed, to go on with the
weather element and the mark "complementarity index not pinned". --go-on weather applies that ruling.
Usage: python3 theta_checks.py <theta_targets.tsv> <out folder> [--go-on weather]
"""
import csv, sys
import pandas as pd
t_p, out = sys.argv[1:3]
go_on = sys.argv[4] if sys.argv[3:4] == ["--go-on"] else None
T = list(csv.DictReader(open(t_p), delimiter="\t"))
SIX = ["communication", "responsibility", "physical", "criticality", "routine", "skills"]
rows, passed = [], {}
for o in ("weather", "cover"):
    d = pd.read_csv(f"{out}/theta_25_0_{o}.csv", index_col="soc10").dropna(subset=["theta"])
    for s in SIX:
        d["without " + s] = d[[c for c in SIX if c != s]].mean(axis=1)
    lo, hi = d.theta.idxmin(), d.theta.idxmax()
    ours = {"lowest theta": d.theta.min(), "highest theta": d.theta.max(), "median theta": d.theta.median()}
    dist = []
    for r in T:
        k = r["item"]
        v = ours[k] if k in ours else d[k.split(" x ")[0]].corr(d[k.split(" x ")[1]])
        p, dec = float(r["printed"]), len(r["printed"].split(".")[1])
        rows.append((o, r["check"], k, r["printed"], f"{v:.4f}", f"{v - p:+.4f}", "equal" if round(v, dec) == p else "differs"))
        if r["check"] == "C2": dist.append(abs(v - p))
    ends = lo == "51-9031" and hi == "29-1022"
    rows.append((o, "C1", "the two occupations at the ends", "51-9031 and 29-1022", f"{lo} and {hi}", "", "equal" if ends else "differs"))
    if ends and all(r[6] == "equal" for r in rows if r[0] == o and r[1] == "C1"):
        passed[o] = sum(dist) / len(dist)
    print(o, "C1", "passed" if o in passed else "FAILED", "| mean distance on Table A.3:", round(sum(dist) / len(dist), 4),
          "| items equal to print:", sum(r[6] == "equal" for r in rows if r[0] == o), "of", len(T) + 1)
csv.writer(open(f"{out}/theta_checks.tsv", "w"), delimiter="\t", lineterminator="\n").writerows(
    [("outdoors_element", "check", "item", "printed", "ours", "difference", "at the printed decimals")] + rows)
if not passed and not go_on:
    sys.exit("STOP S1: no file passes C1")
pick = min(passed, key=passed.get) if passed else go_on
pd.read_csv(f"{out}/theta_25_0_{pick}.csv", index_col="soc10").to_csv(f"{out}/theta.csv")
open(f"{out}/theta_picked.txt", "w").write(pick + "\n")
print("used:", pick, "" if passed else "(no file passes C1; mark: complementarity index not pinned)")
