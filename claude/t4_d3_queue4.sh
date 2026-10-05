#!/bin/bash
# T4/D3 queue 4: strong-PNM depth at n = 6 in the rows AO, SO (screens over all reduced shapes) and MT/AOMT/SOMT. 2 workers.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
$PY t4_d3_search.py pnm --effect strongPNM --n 6 --rows MT,AOMT,SOMT --mode screen --n_random 500 --top 25 --out t4_data/d3/strong_n6_MT.json
$PY t4_d3_search.py pnm --effect strongPNM --n 6 --rows AO,AOMT --mode screen --n_random 300 --top 25 --n_seeds 4 --out t4_data/d3/strong_n6_AO.json
$PY t4_d3_search.py pnm --effect strongPNM --n 6 --rows SO,SOMT --mode screen --n_random 300 --top 25 --n_seeds 4 --out t4_data/d3/strong_n6_SO.json
echo done > t4_data/d3/queue4_done.txt
