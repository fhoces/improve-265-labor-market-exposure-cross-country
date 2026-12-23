"""Does shares.py run, and does its exposure split equal the finished one of the companion study? Theta here is MADE UP, FOR
EXECUTION ONLY (random numbers), so no share by complementarity from this test means anything and none is printed.
Usage: python3 shares_with_made_up_theta.py <AIOE xlsx> <isco xlsx> <acs_cells.csv> <socp_inventory.tsv> <variants.csv of the companion study>"""
import csv, os, subprocess, sys, tempfile
import numpy as np, pandas as pd
a, x, cells, inv, var = sys.argv[1:6]
code = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code")
with tempfile.TemporaryDirectory() as d:
    s = pd.read_excel(a, sheet_name="Appendix A", dtype=str)["SOC Code"].str.strip()
    pd.DataFrame({"soc10": s, "theta": np.random.default_rng(1).random(len(s))}).to_csv(d + "/theta.csv", index=False)
    subprocess.run([sys.executable, code + "/shares.py", a, x, d + "/theta.csv", cells, inv, d], check=True)
    ours = pd.read_csv(d + "/figure7_us.csv")
for r, o in zip(ours.itertuples(), csv.DictReader(open(var))):
    ok = abs(r.HEHC + r.HELC - float(o["share_percent"])) < 1e-9 and abs(r.HEHC + r.HELC + r.LE - 100) < 1e-9
    print(r.run[:7], "| high exposure in all equals the companion study:", "passed" if ok else "FAILED")
