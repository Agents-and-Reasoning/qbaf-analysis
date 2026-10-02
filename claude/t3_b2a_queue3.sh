#!/bin/bash
# T3/B2a search queue, part 3 [Claude]: DFQuAD at n=6 (left out of part 2). Resumable.
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2a
until [ -f $D/n5_gen_screen.json ]; do sleep 10; done
run() { out=$1; shift; if [ -f "$out" ]; then echo "skip $out"; else $PY t3_b2a_search.py "$@" --out "$out"; fi; }
run $D/n6_MT_full_dfquad.json   --n 6 --rows MT --mode full   --n-random 2000 --de-runs 1 --de-maxiter 200 --sems DFQuAD --incomp-only
run $D/n6_SO_screen_dfquad.json --n 6 --rows SO --mode screen --n-random 500  --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000 --sems DFQuAD
run $D/n6_AO_screen_dfquad.json --n 6 --rows AO --mode screen --n-random 500  --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000 --sems DFQuAD
echo QUEUE3_DONE
