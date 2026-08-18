# Shared R helpers

`paths.R` resolves the repository root and the week folder whether a
script is launched with `Rscript` or sourced from RStudio. The week
scripts currently inline the same logic so they stay self-contained;
source this file if you add a new week.

```r
source("R/paths.R")
p <- resolve_paths("week1_r_analysis")
p$raw        # data/raw
p$processed  # data/processed
p$outputs    # week1_r_analysis/outputs
p$plots      # week1_r_analysis/plots
```
