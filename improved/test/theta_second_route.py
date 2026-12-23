"""Second computation of theta (weather element), plain Python, sharing no code with code/.
Usage: python3 theta_second_route.py <db_25_0_text.zip> <theta_25_0_weather.csv>"""
import csv, io, sys, zipfile
from collections import defaultdict
from statistics import mean
G = [["4.C.1.a.2.l", "4.C.1.a.2.c"], ["4.C.1.c.2", "4.C.1.c.1"], ["4.C.2.a.1.c", "4.C.2.a.3"],
     ["4.C.3.a.1", "4.C.3.a.4", "4.C.3.a.2.b"], ["4.C.3.b.2", "4.C.3.b.8"]]
v, jz = defaultdict(list), defaultdict(list)
with zipfile.ZipFile(sys.argv[1]) as z:
    rows = lambda n: csv.DictReader(io.TextIOWrapper(z.open("db_25_0_text/" + n), "utf-8"), delimiter="\t")
    for r in rows("Work Context.txt"):
        if r["Scale ID"] == "CX":
            v[r["O*NET-SOC Code"][:7], r["Element ID"]].append(25 * float(r["Data Value"]) - 25)
    for r in rows("Job Zones.txt"):
        jz[r["O*NET-SOC Code"][:7]].append(20 * int(r["Job Zone"]))
worst = n = 0
for r in csv.DictReader(open(sys.argv[2])):
    if r["theta"]:
        s = r["soc10"]
        val = lambda e: 100 - mean(v[s, e]) if e == "4.C.3.b.2" else mean(v[s, e])
        t = mean([mean(map(val, g)) for g in G] + [mean(jz[s])]) / 100
        worst = max(worst, abs(t - float(r["theta"]))); n += 1
print("occupations compared", n, "largest difference", worst, "passed" if worst < 1e-9 else "FAILED")
