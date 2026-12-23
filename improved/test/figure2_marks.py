"""Second check, 23 December 2026, after the result: does the index put the paper's nine named occupations where Figure 2
(page 15) puts them? The figure is an image. The numbers below are the centres of the nine red crosses in its pixels: the axis
ticks 0.8 and 0.3 are at rows 89 and 1155, the ticks 5 and 7 at columns 330 and 1313. The exposure axis identifies each
occupation. Nothing here feeds the shares.
Usage: python3 figure2_marks.py <theta.csv> <index_isco.csv> <acs_cells.csv> <socp_inventory.tsv> <out folder>"""
import sys
import numpy as np, pandas as pd
theta_p, ix_p, cells_p, inv_p, out = sys.argv[1:6]
MARKS = {"29-1022": ("Surgeons", 131, 786), "23-1023": ("Judges", 287, 1170), "53-2011": ("Airline pilots", 293, 793),
         "23-1011": ("Lawyers", 375, 1133), "53-3032": ("Truck drivers", 561.5, 584), "19-3011": ("Economists", 632, 1150),
         "27-2031": ("Dancers", 638.5, 247.5), "41-9041": ("Telemarketers", 906.5, 1086.5), "35-9021": ("Dishwashers", 923, 454)}
MEDIAN_ROW = 566.5
y = lambda r: 0.8 - (r - 89) / (1155 - 89) * 0.5
d = pd.read_csv(theta_p, index_col="soc10")
med, med_paper = d.theta.median(), y(MEDIAN_ROW)
col = pd.Series({k: v[2] for k, v in MARKS.items()})
fit = np.polyfit(d.aioe[col.index], col, 1)
off = (np.polyval(fit, d.aioe[col.index]) - col).abs().max()
assert off < 3, "a mark does not sit at the exposure score of the occupation it is matched to"
rows = []
for k, (name, r, _) in MARKS.items():
    p, o = y(r), d.theta[k]
    rows.append((k, name, f"{p:.3f}", f"{o:.3f}", f"{o - p:+.3f}", f"{(o - med) - (p - med_paper):+.3f}", "same" if (p > med_paper) == (o > med) else "other"))
rows.append(("", "median, the red line", f"{med_paper:.3f}", f"{med:.3f}", f"{med - med_paper:+.3f}", "", ""))
t = pd.DataFrame(rows, columns=["soc10", "mark", "figure_2", "this_work", "difference", "difference_from_the_median", "side_of_the_median"])
t.to_csv(f"{out}/figure2_marks.tsv", sep="\t", index=False)
print(t.to_string(index=False)); print(f"largest distance of a mark from its exposure score: {off:.1f} pixels")
# Employment just above and just below the complementarity cut, among high-exposure jobs.
ix = pd.read_csv(ix_p, dtype={"isco": str}).set_index("isco")
m = ix[ix.index.str.fullmatch(r"\d{4}")].dropna().median()
w = pd.read_csv(cells_p, dtype={"SOCP": str}).groupby("SOCP").weight.sum()
v = {r.SOCP: ix.reindex(r.isco.split()).dropna().mean() - m for r in pd.read_csv(inv_p, sep="\t", dtype=str, keep_default_na=False).itertuples()}
v = pd.DataFrame(v).T.dropna(); s = 100 * w[v.index] / w[v.index].sum(); hi = v.aioe > 0
for b in (0.005, 0.02):
    print(f"high exposure, within {b} of the cut: {s[hi & v.theta.between(0, b)].sum():.1f} percent of employment above it, {s[hi & v.theta.between(-b, 0)].sum():.1f} below it")
