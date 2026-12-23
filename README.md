# Improvement of "Labor Market Exposure to AI: Cross-country Differences and Distributional Implications" (Pizzinelli and others)

Version of 31 May 2024. An earlier version is IMF Working Paper 23/216, 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code,
written from the authors' description, that builds their index of potential complementarity from public files and computes
the share of US jobs with high exposure to AI and low complementarity. The result, 23.6 percent, misses the published 30.2.
The repository holds none of the authors' materials and no input data. Everything is in `improved/`.

## Where to get the original materials

- **The paper**, version of 31 May 2024: https://drive.google.com/file/d/1On-w3BUq5MkR4flcNjlLklm4oY--BxM3/view (linked from the pages of two authors).
- **The authors' code and data**: none published. Section 2 of the report lists the places searched.
- **Public inputs** (addresses and checksums in `improved/inputs/SOURCES.tsv`):
  - O*NET 25.0, text files: https://www.onetcenter.org/dl_files/database/db_25_0_text.zip
  - 2019 American Community Survey 1-year person file (568 MB): https://www2.census.gov/programs-surveys/acs/data/pums/2019/1-Year/csv_pus.zip
  - The Census Bureau's list of occupation codes: https://www2.census.gov/programs-surveys/demo/guidance/industry-occupation/2018-ACS-PUMS-and-2018-SIPP-Public-Use-Occupation-Code-List.xlsx
  - The exposure index of Felten, Raj and Seamans (2021): https://github.com/AIOE-Data/AIOE, file `AIOE_DataAppendix.xlsx`.
    The repository states no licence, so its scores are not kept here.
  - The two tables between occupation codes of the Bureau of Labor Statistics, https://www.bls.gov/soc/ and
    https://www.bls.gov/soc/2018/. See section 7 of the report for the copies used.

The survey mapping is shared with the improvement of a related study: https://github.com/fhoces/improve-44-genai-future-of-work.
`improved/out/theta_by_occupation.csv` is derived from the O*NET 25.0 Database by the U.S. Department of Labor, Employment and
Training Administration (USDOL/ETA), used under the CC BY 4.0 license. The scores were rescaled and averaged here. USDOL/ETA has not
approved, endorsed or tested these modifications.

## Running

Python 3 with pandas, numpy and openpyxl. From `improved/`, with the six input files downloaded (about a minute):

    sh run_all.sh <csv_pus.zip> <Census occupation code list> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx> <db_25_0_text.zip>
