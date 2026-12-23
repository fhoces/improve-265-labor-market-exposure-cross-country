#!/bin/sh
# Usage: sh run_all.sh <csv_pus.zip> <Census PUMS occupation code list xlsx> <AIOE_DataAppendix.xlsx> <isco_soc_crosswalk.xlsx> <soc_2010_to_2018_crosswalk.xlsx> <db_25_0_text.zip>
set -e
[ $# -eq 6 ] || { echo "six files are needed, see the first lines of this script"; exit 1; }
here=$(cd "$(dirname "$0")" && pwd); out="$here/out"; c="$here/code"; mkdir -p "$out"
python3 "$c/theta.py" "$6" "$3" "$out"
python3 "$c/theta_checks.py" "$c/theta_targets.tsv" "$out" --go-on weather
python3 "$here/test/theta_second_route.py" "$6" "$out/theta_25_0_weather.csv" | tee "$out/theta_second_route.txt"
python3 "$c/extract_acs.py" "$1" "$out"
python3 "$c/acs_codes.py" "$2" "$5" "$4" "$out" > "$out/socp_inventory_checks.txt"
python3 "$c/shares.py" "$3" "$4" "$out/theta.csv" "$out/acs_cells.csv" "$out/socp_inventory.tsv" "$out"
python3 "$c/compare.py" "$c/targets.tsv" "$out"
python3 "$here/test/second_route.py" "$1" "$2" "$3" "$4" "$5" "$out/theta.csv" "$out/figure7_us.csv" | tee "$out/second_route.txt"
python3 "$here/test/figure2_marks.py" "$out/theta.csv" "$out/index_isco.csv" "$out/acs_cells.csv" "$out/socp_inventory.tsv" "$out" | tee "$out/figure2_marks.txt"
# The index without the exposure scores, which belong to other authors
python3 -c 'import sys, pandas as pd; pd.read_csv(sys.argv[1], index_col="soc10").drop(columns="aioe").round(6).to_csv(sys.argv[2])' "$out/theta.csv" "$out/theta_by_occupation.csv"
