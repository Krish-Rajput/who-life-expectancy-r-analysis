#!/usr/bin/env bash
# Reproduce the four-week analysis and rebuild the Word reports.
# Run from the repository root:
#   chmod +x run_pipeline.sh
#   ./run_pipeline.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"
RSCRIPT="${RSCRIPT:-Rscript}"

echo "== 0. Check tools =="
command -v "$RSCRIPT" >/dev/null || { echo "Rscript not found"; exit 1; }
command -v "$PYTHON"  >/dev/null || { echo "python3 not found"; exit 1; }

echo "== 0b. Python packages =="
"$PYTHON" -m pip install -q -r requirements.txt

echo "== 0c. R packages (CRAN; skip if already present) =="
"$RSCRIPT" install_r_packages.R

echo "== Week 1: clean + EDA =="
"$RSCRIPT" week1_r_analysis/scripts/01_data_cleaning_eda.R
"$PYTHON"  week1_r_analysis/scripts/create_visuals.py
"$PYTHON"  tools/compact_plots.py week1_r_analysis
"$PYTHON"  week1_r_analysis/scripts/build_docx.py

echo "== Week 2: narrative charts =="
"$RSCRIPT" week2_viz/scripts/02_visualizations.R
"$PYTHON"  tools/compact_plots.py week2_viz
"$PYTHON"  week2_viz/scripts/build_week2_docx.py

echo "== Week 3: tests + models =="
"$RSCRIPT" week3_model/scripts/03_stats_and_models.R
"$PYTHON"  week3_model/scripts/create_screenshots.py
"$PYTHON"  tools/compact_plots.py week3_model
"$PYTHON"  week3_model/scripts/build_week3_docx.py

echo "== Week 4: capstone report =="
"$PYTHON"  week4_capstone/scripts/make_cover.py
"$PYTHON"  tools/compact_plots.py week4_capstone
"$PYTHON"  week4_capstone/scripts/build_week4_docx.py

echo
echo "Reports written to reports/ :"
ls -lh reports/*.docx
echo
echo "Done."
