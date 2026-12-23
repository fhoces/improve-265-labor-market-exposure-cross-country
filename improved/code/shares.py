"""US employment by exposure (AIOE) and complementarity (theta), 2019 ACS: the US bar of Figure 7.

Default: a worker gets the simple average AIOE and the simple average theta of the ISCO-08 codes that the ACS occupation
code reaches. High means strictly above the unweighted median over ISCO-08 four-digit codes. The mapping of survey codes is
the one fixed on 22 December 2026 for the study "Gen-AI: Artificial Intelligence and the Future of Work", unchanged.
Four variants, named in the plan of 21 November 2026, are run once each and reported. None replaces the default.

Usage: python3 shares.py <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <theta csv> <acs_cells.csv> <socp_inventory.tsv> <out folder>
"""
import sys
import numpy as np
import pandas as pd
from isco import is_unit_group, read_indexes, read_xisco, to_isco

aioe_p, x_p, theta_p, cells_p, inv_p, out = sys.argv[1:7]
idx = read_indexes(aioe_p)
idx["theta"] = pd.read_csv(theta_p, index_col="soc10").theta
x = read_xisco(x_p)
inv = pd.read_csv(inv_p, sep="\t", dtype=str, keep_default_na=False)
reach = {r.SOCP: r.isco.split() for r in inv.itertuples()}
soc10 = {r.SOCP: r.soc10.split() for r in inv.itertuples()}
t = pd.read_csv(cells_p, dtype={"SOCP": str}).groupby("SOCP")[["records", "weight"]].sum()
GROUPS = ["HEHC", "HELC", "LE"]


def group(a, th, med):
    return "LE" if a <= med.aioe else "HEHC" if th > med.theta else "HELC"


def one_place(ix, med, w="weight"):
    """Each ACS code placed once, by the averages of the ISCO codes that have both indexes."""
    tot, where = dict.fromkeys(GROUPS, 0.0), {}
    for k, n in t[w].items():
        v = ix.reindex(reach[k]).dropna()
        if len(v):
            where[k] = group(v.aioe.mean(), v.theta.mean(), med)
            tot[where[k]] += n
    return {g: 100 * n / sum(tot.values()) for g, n in tot.items()}, where


ix = to_isco(idx, x)[["aioe", "theta"]]
unit = is_unit_group(ix.index)
med = ix[unit].median()
default, where = one_place(ix, med)
covered = 100 * t.weight[t.index.isin(list(where))].sum() / t.weight.sum()
if covered < 95:
    sys.exit("STOP S3: less than 95 percent of employment reaches both indexes")
runs = [("default", default, med), ("a: medians over the SOC 2010 occupations", one_place(ix, idx.median())[0], idx.median()),
        ("b: no survey weights", one_place(ix, med, "records")[0], med)]
tot = dict.fromkeys(GROUPS, 0.0)
for k, n in t.weight.items():
    v = ix.reindex(reach[k]).dropna()
    for a, th in zip(v.aioe, v.theta):
        tot[group(a, th, med)] += n / len(v)
runs.append(("c: a worker split equally across the ISCO codes reached", {g: 100 * n / sum(tot.values()) for g, n in tot.items()}, med))
ew = pd.Series(0.0, index=sorted(set(x.soc10)))
for k, n in t.weight.items():
    for c in soc10[k]:
        ew[c] = ew.get(c, 0.0) + n / len(soc10[k])
j = x.merge(idx, left_on="soc10", right_index=True)
j["w"] = j.soc10.map(ew).fillna(0.0)
def wmean(g, col):
    g = g.dropna(subset=[col])
    return np.nan if g.empty else np.average(g[col], weights=g.w) if g.w.sum() > 0 else g[col].mean()
wx = pd.DataFrame({c: {i: wmean(g, c) for i, g in j.groupby("isco")} for c in ("aioe", "theta")}).reindex(ix.index)
wmed = wx[unit].median()
runs.append(("d: employment-weighted averages in the crosswalk", one_place(wx, wmed)[0], wmed))
pd.DataFrame([(n, *(r[g] for g in GROUPS), m.aioe, m.theta) for n, r, m in runs],
             columns=["run", *GROUPS, "median_aioe", "median_theta"]).to_csv(f"{out}/figure7_us.csv", index=False)
ix.to_csv(f"{out}/index_isco.csv")
t.assign(group=pd.Series(where)).to_csv(f"{out}/acs_groups.csv")
print(f"four-digit ISCO codes with both indexes: {len(ix[unit].dropna())}; employment covered: {covered:.2f} percent")
