# Data

One copy of the dataset lives here. Every week script reads from this
folder. Do not duplicate the CSVs inside the week directories.

```
data/
  raw/Life_Expectancy_Data.csv          2,938 × 22   original extract
  processed/life_expectancy_cleaned.csv 2,928 × 59   Week 1 output
```

## Provenance

Public WHO Life Expectancy panel (Global Health Observatory health
indicators merged with United Nations national-accounts series), widely
circulated as the Kaggle extract
[kumarajarshi/life-expectancy-who](https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who).

The raw file used here was downloaded from the GitHub mirror

`https://raw.githubusercontent.com/Vipul97/life-expectancy-prediction/master/Life%20Expectancy%20Data.csv`

- Rows: 2,938 country–years
- Columns: 22
- Coverage: 193 countries, calendar years 2000–2015

## What Week 1 changes

- 10 micro-state rows with no life-expectancy value are dropped
  (2,938 → 2,928; 193 → 183 countries).
- Headers are converted to `snake_case`.
- Covariate holes are filled by within-country linear interpolation,
  then a development-status median; missingness flags are kept.
- Six moderate tails are winsorised; population/GDP unit-mixing spikes
  are repaired.
- `log_*`, `z_*`, `mm_*`, `status_developed`, `year_c` columns are added.

Re-running `week1_r_analysis/scripts/01_data_cleaning_eda.R` overwrites
`processed/life_expectancy_cleaned.csv`.

## Encoding note

`Côte d'Ivoire` may appear in the cleaned CSV as the literal characters
`C<U+00F4>te d'Ivoire` depending on how the file was written. Weeks 2
and 3 rewrite that string on load.

## Citation

World Health Organization. Global Health Observatory data repository.
<https://www.who.int/data/gho>
