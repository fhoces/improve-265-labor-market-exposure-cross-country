"""Set the results beside the printed numbers. The match rule was fixed before the shares were computed (targets.tsv).
Usage: python3 compare.py <targets.tsv> <out folder>"""
import csv, sys
t_p, out = sys.argv[1:3]
T = {r["item"].split(":")[0]: r for r in csv.DictReader(open(t_p), delimiter="\t")}
R = list(csv.DictReader(open(f"{out}/figure7_us.csv")))
P = {g: float(T[g]["printed"]) for g in ("HELC", "HEHC", "LE")}
rows = [("run", "group", "printed", "this work", "difference", "result")]
for r in R:
    for g in P:
        x = float(r[g])
        res = "" if g != "HELC" else "match" if round(x, 1) == P[g] else "miss"
        rows.append((r["run"], g, P[g], f"{x:.2f}", f"{x - P[g]:+.2f}", res + (", not adopted" if res and r["run"] != "default" else "")))
d = {g: float(R[0][g]) for g in P}
rows.append(("default", "HEHC and HELC together", "59.7", f"{d['HEHC'] + d['HELC']:.2f}", f"{d['HEHC'] + d['HELC'] - 59.7:+.2f}", ""))
for g in ("HELC", "HEHC"):
    p, x = float(T[f"variant a, {g}"]["printed"]), float(R[1][g])
    rows.append(("a, against Table A.6", g, p, f"{x:.2f}", f"{x - p:+.2f}", ""))
csv.writer(open(f"{out}/checks.tsv", "w"), delimiter="\t", lineterminator="\n").writerows(rows)
for r in rows: print(" | ".join(map(str, r)))
