"""Second computation of the default and of variant b, sharing no code with code/, from the survey zip. It takes the finished
theta file (checked by theta_second_route.py) and finds the content of the combined codes by OCCP where code/ uses SOCP.
Usage: python3 second_route.py <csv_pus.zip> <PUMS code list xlsx> <AIOE xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx> <theta.csv> <figure7_us.csv>
"""
import csv, io, re, statistics, sys, zipfile
from collections import defaultdict
import openpyxl

zp, lst, aioe_p, xi_p, xs_p, theta_p, ours_p = sys.argv[1:8]
sheet = lambda p, s: list(openpyxl.load_workbook(p, read_only=True, data_only=True)[s].iter_rows(values_only=True))

aioe = {r[0].strip(): float(r[2]) for r in sheet(aioe_p, "Appendix A")[1:] if r[0]}
theta = {r["soc10"]: float(r["theta"]) for r in csv.DictReader(open(theta_p)) if r["theta"]}
isco_soc, soc_isco = defaultdict(set), defaultdict(set)
for r in sheet(xi_p, "ISCO-08 to 2010 SOC")[1:]:
    if r[0] and r[2]:
        isco_soc[str(r[0]).strip()].add(r[2].strip()); soc_isco[r[2].strip()].add(str(r[0]).strip())
ix, tx = {}, {}
for i, socs in isco_soc.items():
    for source, target in ((aioe, ix), (theta, tx)):
        have = [source[s] for s in socs if s in source]
        if have:
            target[i] = sum(have) / len(have)
four = [i for i in ix if len(i) == 4]             # 211 and 315 are three-digit groups, not occupations
cut = statistics.median(ix[i] for i in four)
cut_t = statistics.median(v for i, v in tx.items() if len(i) == 4)
to10 = defaultdict(set)
for r in sheet(xs_p, "Sorted by 2010")[9:]:
    if r[0] and r[2]:
        to10[r[2].strip()].add(r[0].strip())

# Blocks of the Census list, by OCCP: every SOC code printed from one four-digit code to the next.
block, cur = defaultdict(list), None
for r in sheet(lst, "ACS")[10:]:
    a = str(r[0]).strip() if r[0] is not None else ""
    b = str(r[1]).strip() if r[1] is not None else ""
    if a:
        cur = a.zfill(4) if re.fullmatch(r"\d{3,4}", a) else None
    if cur and re.fullmatch(r"\d\d-\w{4}", b):
        block[cur].append(b)
owner = {}
for size in range(7, 2, -1):                      # longest prefix first
    for occ, codes in block.items():
        for c in codes:
            p = c if c in to10 else re.sub(r"(0+|[XY]+)$", "", c)
            if len(p) == size:
                for d in to10:
                    if d.startswith(p) and d not in owner:
                        owner[d] = occ
score = {}
reach = defaultdict(set)
for d, occ in owner.items():
    for s in to10[d]:
        reach[occ] |= soc_isco.get(s, set())
for occ, iscos in reach.items():
    have = [i for i in iscos if i in ix and i in tx]
    if have:
        a, t = (statistics.fmean(m[i] for i in have) for m in (ix, tx))
        score[occ] = "LE" if a <= cut else "HEHC" if t > cut_t else "HELC"

weight, count, skipped = defaultdict(int), defaultdict(int), 0
with zipfile.ZipFile(zp) as z:
    for name in ("psam_pusa.csv", "psam_pusb.csv"):
        rd = csv.reader(io.TextIOWrapper(z.open(name), "utf-8"))
        h = next(rd); A, E, W, O = (h.index(c) for c in ("AGEP", "ESR", "PWGTP", "OCCP"))
        for r in rd:
            if r[E] in ("1", "2", "4", "5") and 16 <= int(r[A]) <= 64:
                g = score.get(r[O].strip().zfill(4))
                if g is None:
                    skipped += int(r[W]); continue
                weight[g] += int(r[W]); count[g] += 1
ours = {r["run"][:2]: r for r in csv.DictReader(open(ours_p))}
for label, tot, key in (("weighted", weight, "de"), ("no weights", count, "b:")):
    for g in ("HEHC", "HELC", "LE"):
        x, o = 100 * tot[g] / sum(tot.values()), float(ours[key][g])
        print(f"{label} {g}: {x:.6f}   code/: {o:.6f}   {'passed' if abs(x - o) < 1e-6 else 'FAILED'}")
print(f"left out: {skipped} weighted workers; medians {cut:.8f} and {cut_t:.8f}")
