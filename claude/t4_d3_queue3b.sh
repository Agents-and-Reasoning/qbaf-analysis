#!/bin/bash
# T4/D3 queue 3b: strong-PNM depth, n = 5, all rows (screen of 62,724 shapes, DE on the top 25 per semantics and row). 2 workers.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
R=gen,AO,SO,CP,MT,AOMT,SOMT
$PY t4_d3_search.py pnm --effect strongPNM --n 5 --rows $R --mode screen --n_random 300 --top 25 --n_seeds 4 --workers 1 --out t4_data/d3/strong_n5.json
echo done > t4_data/d3/queue3b_done.txt
