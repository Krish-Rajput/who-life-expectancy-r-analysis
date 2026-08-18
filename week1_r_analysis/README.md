# Week 1 — Data cleaning and preliminary analysis

R pipeline that turns the raw 2,938 × 22 WHO extract into a modelling-ready
2,928 × 59 panel, with a documented missingness strategy, outlier audit,
transforms, EDA, and a preliminary OLS snapshot.

```bash
Rscript week1_r_analysis/scripts/01_data_cleaning_eda.R
python3 week1_r_analysis/scripts/create_visuals.py
python3 tools/compact_plots.py week1_r_analysis
python3 week1_r_analysis/scripts/build_docx.py
```

| Path | Role |
|---|---|
| `scripts/01_data_cleaning_eda.R` | Cleaning, EDA, inference, CSV export |
| `scripts/create_visuals.py` | Console screenshots, flowchart, decision tree |
| `scripts/build_docx.py` | Word report → `reports/` |
| `outputs/` | Console transcripts and tables |
| `plots/` · `plots_compact/` | Full-resolution and compressed figures |

Reads `data/raw/Life_Expectancy_Data.csv`.
Writes `data/processed/life_expectancy_cleaned.csv`.
