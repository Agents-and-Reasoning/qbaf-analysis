#!/bin/bash
# T3/B2b job queue 4 (one process at a time). [Added by Claude]
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2b
$PY t3_b2b_eb_shapes.py EulerBased s 1 3 6 eb_somt_shapes_n3-6 2 300 > $D/log_eb_somt.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBasedTop a 0 3 5 ebt_ao_shapes_n3-5 1 150 > $D/log_ebt_ao.txt 2>&1
$PY t3_b2b_eb_shapes.py QuadraticEnergy s 0 3 5 qe_so_shapes_n3-5 1 150 > $D/log_qe_so.txt 2>&1
$PY t3_b2b_eb_shapes.py SquaredDFQuAD s 0 3 5 sd_so_shapes_n3-5 1 150 > $D/log_sd_so.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBased s 0 3 5 eb_so_shapes_n3-5 1 150 > $D/log_eb_so.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBased both 1 3 5 eb_mt_shapes_n3-5 1 150 > $D/log_eb_mt.txt 2>&1
echo queue4 done > $D/queue4_done.txt
