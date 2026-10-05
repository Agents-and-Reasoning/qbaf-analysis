#!/bin/bash
# T3/B2b job queue 2 (one process at a time). [Added by Claude]
cd /c/Users/kcyra/Desktop/git/Research/nme-nb/claude
PY=../../.venv/Scripts/python
D=t3_data/b2b
for S in SquaredDFQuAD EulerBasedTop QuadraticEnergy; do
  $PY t3_b2b_exhaustive.py $S aa aa > $D/log_exh_${S}_aa_aa.txt 2>&1
done
for S in QuadraticEnergy SquaredDFQuAD EulerBased EulerBasedTop; do
  $PY t3_b2b_exhaustive.py $S ss ss > $D/log_exh_${S}_ss_ss.txt 2>&1
done
