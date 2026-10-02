#!/bin/bash
# T4/D3 queue 3: strong-PNM depth over two-topic reduced shapes (T3/B2a shapes; x reaches both topics), all Table-1 rows,
# n = 3 (full), 4 (screen, top 40), 5 (screen, top 25); weak-PNM n = 3, 4 as a cross-check of T3/B2a. 2 workers.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
R=gen,AO,SO,CP,MT,AOMT,SOMT
$PY t4_d3_search.py pnm --effect strongPNM --n 3 --rows $R --mode full --n_random 5000 --out t4_data/d3/strong_n3.json
$PY t4_d3_search.py pnm --effect strongPNM --n 4 --rows $R --mode screen --n_random 2000 --top 40 --out t4_data/d3/strong_n4.json
$PY t4_d3_search.py pnm --effect weakPNM --n 3 --rows $R --mode full --n_random 5000 --out t4_data/d3/weak_n3.json
$PY t4_d3_search.py pnm --effect weakPNM --n 4 --rows $R --mode screen --n_random 2000 --top 40 --out t4_data/d3/weak_n4.json
echo done > t4_data/d3/queue3_done.txt
