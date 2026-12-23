#!/usr/bin/env bash
# One command: rebuilds data, frozen split, non-LLM baselines and the results tables (Project Card field 8).
set -e
cd "$(dirname "$0")"
python3 src/prepare_data.py data/raw/PEDro_11112026.ris
python3 src/baselines.py
for s in dev test; do for sub in all abstract; do python3 src/evaluate.py --split $s --subset $sub; done; done
# TIDieR inter-rater results (from annotation/, independent of the PEDro export)
python3 src/tidier_analysis.py
