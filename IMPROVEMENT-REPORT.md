# Improvement report: Labor Market Exposure to AI

| | |
|---|---|
| Study | Labor Market Exposure to AI: Cross-country Differences and Distributional Implications |
| Authors | Carlo Pizzinelli, Augustus Panton, Marina M. Tavares, Mauro Cazzaniga and Longji Li, 2023, newer version 2024 |
| Version used | The version of 31 May 2024, linked from two authors' pages, https://drive.google.com/file/d/1On-w3BUq5MkR4flcNjlLklm4oY--BxM3/view. Page numbers are the printed ones. An earlier version is IMF Working Paper 23/216 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: the calculation runs from the raw public files, and the main number does not match; marks "our code", "our choices for unstated parameters" and "complementarity index not pinned" |
| Date | 23 December 2026 |
| Done by | Fable 5.2 (plan, 21 November 2026) and Claude Opus 5.6 (update of the plan, code, report), checked by a second agent of the same model, under the census project's improvement protocol |
| Cost | 4.05 dollars at API list prices: 1.79 for the searches, the code and its checks and 2.26 for the second check and this repository |

## 1. Summary
The authors describe their method but published no code and no data. This work adds code that builds their index of
potential complementarity from public O*NET files, and computes the share of US jobs with high exposure to AI and low
complementarity in 2019. It gives **23.6 percent, against 30.2 in print** (page 25), so the calculation runs but the number
does not match.

**The index also misses the values the paper prints for it** (page 13). The gap is about the same at the three points, and also
for most of the occupations named in the paper's Figure 2, and a cut at the median ignores a common gap (section 4):

| Index of potential complementarity | Printed | This work |
|---|---|---|
| Lowest | 0.31, Hand Cutters and Trimmers | 0.34, Models. Hand Cutters and Trimmers are second lowest, 0.35 |
| Median | 0.58 | 0.61 |
| Highest | 0.78, Oral and Maxillofacial Surgeons | 0.82, the same occupation |

## 2. What the authors published
- **The paper**, in the two versions above. No code, no data, no table by occupation, no statement on data. The deciding
  number is 30.2 in the newer version and 29.7 in the earlier one. The text of the method is the same in both.

Places searched for a package or a posted index:

- 17 to 19 November 2026: the IMF page of the paper and its list of files, the IMF pages of the authors that could be opened,
  the pages of three authors (Pizzinelli, Tavares, Cazzaniga), GitHub and Zenodo. Nothing.
- 22 December 2026, for the companion note "Gen-AI: Artificial Intelligence and the Future of Work", which uses the same
  index: Crossref, GitHub, Zenodo, OSF and Hugging Face. Nothing.
- 23 December 2026: DataCite, which registers the packages of Harvard Dataverse, openICPSR, Zenodo and Dryad. Nothing.

## 3. What was improved
All code is in `code/`.

- `theta.py` builds the index for US occupations, from 11 O*NET work contexts and the job zone, as the paper says (pages 10
  to 13). This is the new part.
- `theta_checks.py` compares it with every statistic the paper prints for its own index.
- `extract_acs.py`, `isco.py` and `acs_codes.py` read the 2019 American Community Survey and bring US occupation codes to the
  international ones (ISCO-08). They are taken unchanged from the finished improvement of the companion note
  (https://github.com/fhoces/improve-44-genai-future-of-work).
- `shares.py` computes the three shares of the US bar of Figure 7, and four variants. `compare.py` sets them beside the
  printed numbers.

## 4. How it was checked
One agent wrote and ran everything. A second agent of the same model ran it again in a clean copy and got identical files. It then
looked for an error of this work behind the miss, and found none. It changed no choice, no code behind a number and no result. It added
one test, `test/figure2_marks.py`, after the result was known.

**What the second agent looked at.** The direction of the 11 work contexts, against O*NET's own answer categories: only the degree of
automation is inverted, as the paper says, and a high score on "Structured versus Unstructured Work" means more freedom. The job
zone times 20. The averages. The median cut: no occupation sits exactly on it. The sample, the year and the weights. It also wrote the whole
calculation once more from the paper's text, with a simpler rule for combined survey codes that leaves out 0.9 percent of
employment: 23.7 and 32.1, against 23.6 and 32.3 here. Every survey code that it could place fell in the same group.

**Order of the decisions.** The plan had a stop: if the index missed the paper's own values, no share was to be computed. It
missed, and the work stopped. The project lead then ruled to go on with the index as it was, and to mark the gap. The
choices and the code were fixed with checksums before the shares were computed (`log/frozen-before-shares.txt`). No other
O*NET release, scale or constant was tried, before or after.

**Main number: does not match.** The rule asked for 30.2 after rounding. A band of 4 percent was not enough, because the
paper prints 30.53 for a different calculation (Table A.6, page 51).

| Share of US employment, 2019 | Published (page 25) | This work | Difference |
|---|---|---|---|
| **High exposure, low complementarity** | **30.2** | **23.6** | **-6.6** |
| High exposure, high complementarity | 29.5 | 32.3 | +2.8 |
| Low exposure | 40.3, read from Figure 7 | 44.1 | +3.8 |

Of the 6.6 points, 3.8 come from too few workers in high-exposure occupations. That gap was already known from the companion
note (55.9 here, 59.7 in print). The other 2.8 come from the split by complementarity.

**The four variants.** Each was named before the result and run once. None matches, and none was adopted.

| Variant | High exposure, low complementarity | High exposure, high complementarity |
|---|---|---|
| a. Medians over the US occupations | 24.5 | 31.9 |
| b. No survey weights | 24.0 | 34.6 |
| c. A worker split over all the international codes reached | 25.1 | 31.0 |
| d. Employment-weighted averages between the two code systems | 22.3 | 33.1 |

Table A.6 of the paper, with medians over US occupations, prints 30.53 and 24.08. Variant a is far from both. The table does
not name its employment source.

**The index: fails on its level, close on its correlations.**

- Lowest, median and highest values: all three miss (section 1).
- Correlations between the six components (Table A.3, page 46): the average distance over 15 pairs is 0.012, the largest 0.032.
- Correlations of the components with exposure (Table A.4): the largest distance is 0.016.
- Correlation of the whole index with exposure (Table A.5, page 48): 0.173 here, 0.170 in print. Leaving out one component at
  a time, the largest distance is 0.006.
- Only 2 of these 28 correlations equal the printed ones at three decimals. So the ingredients look right, but the input files
  or a step differ from the authors'. All pairs are in `out/theta_checks.tsv`.
- Groups are cut at the median, so an error of the same size in every occupation would change no share. What matters is
  which occupations change order.
- **Figure 2 (page 15) marks nine named occupations**, so it shows the authors' own index for them. Seven of the nine are higher here by almost
  the same amount, 0.033 to 0.039, and so is the median (0.033). Two differ otherwise: airline pilots (0.071 higher) and
  truck drivers (0.022 lower). Eight of the nine are on the same side of the median as in the figure. Truck drivers are not, and they
  are a low-exposure occupation. All nine are in `out/figure2_marks.tsv`.
- So the index is probably not the main reason for the miss. Only 1.3 percent of employment is in high-exposure jobs less than 0.005
  above the complementarity cut, and 3.7 percent less than 0.02 above it. Nine occupations do not prove it for all 773.

**Other US numbers.** They depend on the exposure index and the occupation codes only, and are the same as in the companion
improvement. The printed column is read in pixels from the newer figures, within about 0.3, because the text kept older values.

| | Printed (Figures 8 and 9) | This work |
|---|---|---|
| Managers, share of employment | 10.2 | 10.2 |
| Professionals, share of employment | 18.2 | 21.9 |
| Women in high-exposure occupations | 70.4 | 66.3 |
| Men in high-exposure occupations | 49.8 | 46.4 |

Professionals are too many here. The step from the survey's occupations to the international codes is not described in the
paper, and is the likely reason for the gap in total exposure. It also decides which complementarity score a worker gets.

**Tests of the code.**

- A second computation of the index, sharing no code with the first: passed, 773 occupations equal.
- A second computation of the shares, from the survey file: passed, the default and variant b equal at six decimals.
- High exposure in all, against the companion improvement: passed, equal in the default and the four variants.
- A full run in a clean copy: passed, all result files that existed before are identical.
- Coverage: passed. 99.55 percent of employment reaches both indexes (the limit was 95). 422 international codes have both.

## 5. What it does not do
- It does not reproduce the authors' number, and it does not show that the number is wrong.
- It does not reproduce the authors' index. The file by occupation, `out/theta_by_occupation.csv`, is this work's version, not theirs.
- It does not build the exposure index adjusted for complementarity, the other five countries, the results by worker group, or
  the new section on job vacancies.
- "High exposure" and "low complementarity" are relative to the median occupation. They do not say how many jobs AI will change.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- **The O*NET release.** The paper names none. Release 25.0 is used, the last one on the 2010 US classification that the paper uses.
- **The scale of the work contexts.** The paper says "a value between 0 to 100" (page 13). The O*NET files run from 1 to 5. Here 1
  becomes 0 and 5 becomes 100.
- **"Exposure to Outdoors Environments"** (page 11). O*NET has two such items. "Outdoors, Exposed to Weather" is used, because its
  correlations are closer to the printed ones (0.012 against 0.026 on Table A.3). "Outdoors, Under Cover" fails on the level too.
- **From detailed O*NET codes to US occupations.** Simple averages.
- **The medians.** Taken over the international four-digit codes, unweighted. The paper does not say this for Figure 7.
- **From survey occupations to international codes, survey weights, and who is counted.** As in the companion improvement. A worker
  whose code reaches several international codes gets the simple average of both indexes, and is placed once.
- **One occupation** (Mathematical Technicians) has no index, because O*NET lacks four of its six components.

## 7. How to get the data
All inputs are public. Addresses and checksums are in `inputs/SOURCES.tsv`. This repository holds no data.

- O*NET 25.0, text files: https://www.onetcenter.org/dl_files/database/db_25_0_text.zip, no sign-in.
- The survey file (568 MB) and the Census Bureau's list of occupation codes: www2.census.gov, no sign-in.
- The exposure index of Felten, Raj and Seamans (2021): https://github.com/AIOE-Data/AIOE.
- The two tables between occupation codes: Bureau of Labor Statistics, https://www.bls.gov/soc/. Copies found in other authors'
  packages were used. They carry the Bureau's name, but were not compared with the ones on its site.

## 8. How to run it
From the folder `improved/`. Python 3 with pandas, numpy and openpyxl. Run with Python 3.11.11, pandas 2.2.3, numpy 1.26.4 and openpyxl 3.1.5. It takes
about two minutes.

```
sh run_all.sh <csv_pus.zip> <Census occupation code list> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx> <db_25_0_text.zip>
```

## 9. Files
- `README.md`: what this is and where to get the original materials. The authors published no files.
- `improved/`: `run_all.sh`; `code/`, the scripts and the printed numbers with the match rule; `test/`, the two second computations,
  the Figure 2 test and a test of the shares on a made-up index; `out/`, the choices, the index, the results and the comparisons;
  `inputs/SOURCES.tsv`, the files to download; `log/`, the versions, the stop, the checksums taken before the shares, and the second check.
- Four files in `out/` carry the exposure scores of other authors and are not in the repository: `theta.csv`, `theta_25_0_weather.csv`,
  `theta_25_0_cover.csv` and `index_isco.csv`. `run_all.sh` makes them.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
