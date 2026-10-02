#!/bin/bash
# T3/B2b job queue 3 (one process at a time). [Added by Claude]
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2b
$PY t3_b2b_eb_shapes.py SquaredDFQuAD a 1 3 6 sd_aomt_shapes_n3-6 2 300 > $D/log_sd_aomt.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBasedTop a 1 3 6 ebt_aomt_shapes_n3-6 2 300 > $D/log_ebt_aomt.txt 2>&1
$PY t3_b2b_eb_shapes.py QuadraticEnergy s 1 3 6 qe_somt_shapes_n3-6 2 300 > $D/log_qe_somt.txt 2>&1
$PY t3_b2b_eb_shapes.py SquaredDFQuAD s 1 3 6 sd_somt_shapes_n3-6 2 300 > $D/log_sd_somt.txt 2>&1
$PY t3_b2b_eb_shapes.py EulerBased a 0 3 5 eb_ao_shapes_n3-5 1 150 > $D/log_eb_ao.txt 2>&1
$PY t3_b2b_eb_shapes.py SquaredDFQuAD a 0 3 5 sd_ao_shapes_n3-5 1 150 > $D/log_sd_ao.txt 2>&1
$PY t3_b2b_eb_shapes.py DFQuAD both 1 3 5 dfquad_mt_shapes_n3-5 1 150 > $D/log_dfquad_mt.txt 2>&1
echo queue3 done > $D/queue3_done.txt
