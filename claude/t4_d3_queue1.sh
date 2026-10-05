#!/bin/bash
# T4/D3 queue 1: NM depth, n <= 4 bipolar (full), n = 4,5 attack-only (full), n = 6 attack-only (screen). 2 workers.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
$PY t4_d3_search.py nm --n 4 --kind bipolar --mode full --out t4_data/d3/nm_n4_gen.json
$PY t4_d3_search.py nm --n 5 --kind attack --mode full --out t4_data/d3/nm_n5_AO.json
$PY t4_d3_search.py nm --n 6 --kind attack --mode screen --n_random 500 --top 60 --out t4_data/d3/nm_n6_AO.json
echo done > t4_data/d3/queue1_done.txt
