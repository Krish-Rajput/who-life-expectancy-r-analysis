# Week 3 — Statistical analysis and predictive modeling

Pre-specified hypothesis tests, a country-stratified 70/30 hold-out
(seed 2026), nested OLS, an rpart tree, a GAM, five-fold country CV,
and residual diagnostics.

Primary model **M3**

```r
life_expectancy ~ schooling + log_gdp + adult_mortality + hiv_aids +
                  status_developed + year_c + region
```

Test-set RMSE 4.16 years against a 9.35-year intercept baseline (−55.5%).

```bash
Rscript week3_model/scripts/03_stats_and_models.R
python3 week3_model/scripts/create_screenshots.py
python3 tools/compact_plots.py week3_model
python3 week3_model/scripts/build_week3_docx.py
```

Reads `data/processed/life_expectancy_cleaned.csv`.
Heavy packages (caret, glmnet, randomForest) are deliberately avoided.
