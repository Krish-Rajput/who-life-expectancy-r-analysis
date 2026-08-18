# Week 2 — Data visualization and insight communication

Eighteen narrative charts (ggplot2 + two lattice panels) answering:
how long do people live, how did that change, and which forces travel
with the extra years?

```bash
Rscript week2_viz/scripts/02_visualizations.R
python3 tools/compact_plots.py week2_viz
python3 week2_viz/scripts/build_week2_docx.py
```

Reads `data/processed/life_expectancy_cleaned.csv`.
Writes figures to `plots/` and the Word report to `reports/`.
