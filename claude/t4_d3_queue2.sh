#!/bin/bash
# T4/D3 queue 2: NM depth, n = 5 bipolar (screen + DE on the top 60 shapes per semantics and row). 2 workers.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
$PY t4_d3_search.py nm --n 5 --kind bipolar --mode screen --n_random 400 --top 60 --out t4_data/d3/nm_n5_gen.json
echo done > t4_data/d3/queue2_done.txt
