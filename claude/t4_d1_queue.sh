#!/bin/sh
# T4 / D1 run queue (after the n=6 FAN3/EQ3 search). Sequential; each step uses at most 2 processes.
cd "$(dirname "$0")"
PY=../../.venv/Scripts/python
$PY t4_d1_ebdir.py > t4_data/d1/log_ebdir.txt 2>&1
$PY t4_d1_search.py --n 0 --fan 4 --stop 1e-6 --out t4_data/d1/fan4.json > t4_data/d1/log_fan4.txt 2>&1
$PY t4_d1_build.py > t4_data/d1/log_build.txt 2>&1
echo QUEUE_DONE >> t4_data/d1/log_build.txt
