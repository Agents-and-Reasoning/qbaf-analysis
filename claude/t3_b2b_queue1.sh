#!/bin/bash
# T3/B2b job queue 1 (one process at a time). [Added by Claude]
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2b
$PY t3_b2b_exhaustive.py EulerBased aa aa > $D/log_exh_EB_aa_aa.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBased a 1 7 7 eb_aomt_shapes_n7 2 300 > $D/log_eb_aomt_n7.txt 2>&1
$PY t3_b2b_eb_chain2.py > $D/log_eb_chain2.txt 2>&1
