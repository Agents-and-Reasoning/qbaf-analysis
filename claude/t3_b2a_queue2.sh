#!/bin/bash
# T3/B2a search queue, part 2 [Claude]. Resumable: finished outputs are skipped, partial ones resumed.
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2a
S4=QuadraticEnergy,SquaredDFQuAD,EulerBased,EulerBasedTop
run() { out=$1; shift; if [ -f "$out" ]; then echo "skip $out"; else $PY t3_b2a_search.py "$@" --out "$out"; fi; }
run $D/n4_full.json        --n 4 --rows gen   --mode full   --n-random 4000 --de-runs 2 --de-maxiter 200
run $D/n5_MT_full.json     --n 5 --rows MT    --mode full   --n-random 4000 --de-runs 2 --de-maxiter 300 --incomp-only
run $D/n5_AOSO_full.json   --n 5 --rows AO,SO --mode full   --n-random 4000 --de-runs 2 --de-maxiter 200
run $D/n6_MT_full.json     --n 6 --rows MT    --mode full   --n-random 2000 --de-runs 1 --de-maxiter 200 --sems $S4 --incomp-only
run $D/n6_AO_screen.json   --n 6 --rows AO    --mode screen --n-random 500  --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000 --sems $S4
run $D/n6_SO_screen.json   --n 6 --rows SO    --mode screen --n-random 500  --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000 --sems $S4
run $D/n5_CP_screen.json   --n 5 --rows CP    --mode screen --n-random 1000 --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000
run $D/n5_gen_screen.json  --n 5 --rows gen   --mode screen --n-random 300  --de-runs 2 --de-maxiter 300 --top 60 --keep-screen 3000
echo QUEUE2_DONE
