"""Build the index of potential complementarity (theta) by US SOC 2010 occupation, from two O*NET files.

Paper (version of 31 May 2024), printed pages 10 to 13: 11 work contexts and the job zone, in six components. Each work
context is on 0 to 100, the automation score is inverted, the job zone is multiplied by 20, each component is the mean of
its parts, and theta is the mean of the six components divided by 100.

Not stated in the paper, and chosen here before any employment share was computed (out/choices.tsv):
  0 to 100 scale     O*NET's context scale CX runs from 1 to 5; (CX - 1) / 4 * 100
  8-digit to SOC     simple mean over the O*NET codes that share the first seven characters
  outdoors           O*NET has two outdoors elements; both are built, theta_checks.py picks by the paper's own statistics
No employment number is read here.

Usage: python3 theta.py <db_25_0_text.zip> <AIOE_DataAppendix.xlsx> <out folder>
"""
import io, sys, zipfile
import pandas as pd
from isco import read_indexes

COMPONENTS = {   # component -> O*NET element -> (name in O*NET, inverted?)
    "communication": {"4.C.1.a.2.l": ("Face-to-Face Discussions", False), "4.C.1.a.2.c": ("Public Speaking", False)},
    "responsibility": {"4.C.1.c.2": ("Responsibility for Outcomes and Results", False),
                       "4.C.1.c.1": ("Responsible for Others' Health and Safety", False)},
    "physical": {"OUTDOORS": (None, False), "4.C.2.a.3": ("Physical Proximity", False)},
    "criticality": {"4.C.3.a.1": ("Consequence of Error", False), "4.C.3.a.4": ("Freedom to Make Decisions", False),
                    "4.C.3.a.2.b": ("Frequency of Decision Making", False)},
    "routine": {"4.C.3.b.2": ("Degree of Automation", True), "4.C.3.b.8": ("Structured versus Unstructured Work", False)},
}
OUTDOORS = {"weather": ("4.C.2.a.1.c", "Outdoors, Exposed to Weather"), "cover": ("4.C.2.a.1.d", "Outdoors, Under Cover")}
SIX = list(COMPONENTS) + ["skills"]


def read(z, name):
    member = next(n for n in z.namelist() if n.endswith("/" + name))
    return pd.read_csv(io.BytesIO(z.read(member)), sep="\t", dtype=str, keep_default_na=False)


def build(z, outdoors):
    wc = read(z, "Work Context.txt")
    wc = wc[wc["Scale ID"] == "CX"]
    names = wc.drop_duplicates("Element ID").set_index("Element ID")["Element Name"]
    score = (wc.assign(v=(wc["Data Value"].astype(float) - 1) / 4 * 100)
               .pivot(index="O*NET-SOC Code", columns="Element ID", values="v"))
    comp = {}
    for c, parts in COMPONENTS.items():
        cols = []
        for e, (name, inverted) in parts.items():
            if e == "OUTDOORS":
                e, name = OUTDOORS[outdoors]
            assert names[e] == name, (e, names[e], name)
            by_soc = score[e].groupby(score.index.str[:7]).mean()
            cols.append(100 - by_soc if inverted else by_soc)
        comp[c] = pd.concat(cols, axis=1).mean(axis=1, skipna=False)
    jz = read(z, "Job Zones.txt")
    comp["skills"] = (jz["Job Zone"].astype(float) * 20).groupby(jz["O*NET-SOC Code"].str[:7]).mean()
    d = pd.DataFrame(comp)[SIX]
    d["theta"] = d[SIX].mean(axis=1, skipna=False) / 100
    return d


if __name__ == "__main__":
    z_p, aioe_p, out = sys.argv[1:4]
    a = pd.read_excel(aioe_p, sheet_name="Appendix A", dtype={"SOC Code": str})
    a.index = a["SOC Code"].str.strip()
    with zipfile.ZipFile(z_p) as z:
        for o in OUTDOORS:
            d = read_indexes(aioe_p).join(build(z, o))
            d.insert(0, "title", a["Occupation Title"])
            d.index.name = "soc10"
            d.to_csv(f"{out}/theta_25_0_{o}.csv")
            assert d[SIX].min().min() >= 0 and d[SIX].max().max() <= 100
            print(o, "occupations", len(d), "with theta", d.theta.notna().sum(), "without:",
                  "; ".join(f"{i} {d.title[i]} ({', '.join(c for c in SIX if pd.isna(d.loc[i, c]))})" for i in d.index[d.theta.isna()]))
