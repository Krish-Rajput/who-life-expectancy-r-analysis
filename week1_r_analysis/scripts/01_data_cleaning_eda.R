################################################################################
# Week 1 Task: Data Cleaning and Preliminary Analysis with R
# Dataset : WHO Life Expectancy (Global Health Observatory / United Nations)
# Period  : 2000-2015 | 193 countries | 2,938 country-year observations
# Author  : Data Analysis Portfolio Submission
# Runtime : R 4.5+ with tidyverse-style packages
################################################################################

suppressPackageStartupMessages({
  library(readr)
  library(dplyr)
  library(tidyr)
  library(stringr)
  library(ggplot2)
  library(scales)
  library(corrplot)
  library(gridExtra)
  library(grid)
})

# ------------------------------------------------------------------------------
# 0. Paths, theme, and helpers
# ------------------------------------------------------------------------------
# Locate this script whether it is launched with Rscript or sourced in RStudio.
.args <- commandArgs(trailingOnly = FALSE)
.file <- sub("^--file=", "", grep("^--file=", .args, value = TRUE))
if (length(.file) && nzchar(.file[[1]])) {
  week_dir <- normalizePath(file.path(dirname(.file[[1]]), ".."), winslash = "/", mustWork = TRUE)
} else if (file.exists("scripts/01_data_cleaning_eda.R")) {
  week_dir <- normalizePath(".", winslash = "/", mustWork = TRUE)
} else if (file.exists("week1_r_analysis/scripts/01_data_cleaning_eda.R")) {
  week_dir <- normalizePath("week1_r_analysis", winslash = "/", mustWork = TRUE)
} else {
  stop("Cannot locate week1_r_analysis. Run from the repo root or week1_r_analysis/.")
}
repo_dir   <- normalizePath(file.path(week_dir, ".."), winslash = "/", mustWork = TRUE)
data_raw_p <- file.path(repo_dir, "data", "raw")
data_p     <- file.path(repo_dir, "data", "processed")
out_p      <- file.path(week_dir, "outputs")
plot_p     <- file.path(week_dir, "plots")
dir.create(data_p, showWarnings = FALSE, recursive = TRUE)
dir.create(out_p,  showWarnings = FALSE, recursive = TRUE)
dir.create(plot_p, showWarnings = FALSE, recursive = TRUE)

sink_file <- function(path, expr) {
  con <- file(path, open = "wt")
  on.exit(close(con), add = TRUE)
  capture.output(expr, file = con, type = "output")
}

write_txt <- function(path, ...) {
  cat(..., file = path, sep = "")
}

# Professional plot theme
theme_report <- function(base_size = 12) {
  theme_minimal(base_size = base_size) +
    theme(
      plot.title        = element_text(face = "bold", size = base_size + 2, colour = "#0F2C59"),
      plot.subtitle     = element_text(colour = "#4A5568", size = base_size - 0.5),
      plot.caption      = element_text(colour = "#718096", size = base_size - 2),
      axis.title        = element_text(face = "bold", colour = "#1A202C"),
      axis.text         = element_text(colour = "#2D3748"),
      legend.title      = element_text(face = "bold"),
      legend.position   = "bottom",
      panel.grid.minor  = element_blank(),
      panel.grid.major  = element_line(colour = "#E2E8F0", linewidth = 0.4),
      plot.background   = element_rect(fill = "white", colour = NA),
      panel.background  = element_rect(fill = "white", colour = NA),
      strip.text        = element_text(face = "bold", colour = "#0F2C59"),
      strip.background  = element_rect(fill = "#E8EEF7", colour = NA)
    )
}
theme_set(theme_report())

status_cols <- c("Developed" = "#1B4F72", "Developing" = "#C0392B")
accent_teal <- "#0E7C7B"
accent_gold <- "#C9A227"
accent_navy <- "#0F2C59"
accent_slate <- "#4A5568"

save_plot <- function(name, plot, w = 10, h = 6.2, dpi = 160) {
  ggsave(file.path(plot_p, name), plot, width = w, height = h, dpi = dpi, bg = "white")
}

# ------------------------------------------------------------------------------
# 1. Load raw data
# ------------------------------------------------------------------------------
raw <- read.csv(
  file.path(data_raw_p, "Life_Expectancy_Data.csv"),
  check.names = FALSE,
  stringsAsFactors = FALSE
)

# Snapshot of original names (leading/trailing spaces are a known issue)
orig_names <- names(raw)

capture.output({
  cat("============================================================\n")
  cat("SECTION 1. RAW DATA INSPECTION\n")
  cat("============================================================\n\n")
  cat("File : Life_Expectancy_Data.csv\n")
  cat("Source: WHO Global Health Observatory + United Nations\n")
  cat("Public listing: https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who\n\n")
  cat("Dimensions (rows x columns): ", nrow(raw), " x ", ncol(raw), "\n", sep = "")
  cat("Memory size (MB): ", round(object.size(raw) / 1024^2, 3), "\n\n", sep = "")
  cat("--- Column names as imported (note irregular spacing) ---\n")
  print(data.frame(index = seq_along(orig_names), name = sprintf("[%s]", orig_names)))
  cat("\n--- str() ---\n")
  str(raw)
  cat("\n--- head(raw, 8) ---\n")
  print(head(raw, 8), row.names = FALSE)
  cat("\n--- tail(raw, 4) ---\n")
  print(tail(raw, 4), row.names = FALSE)
  cat("\n--- summary(raw) ---\n")
  print(summary(raw))
  cat("\n--- Unique countries / years / status ---\n")
  cat("n countries : ", length(unique(raw[[1]])), "\n", sep = "")
  cat("year range  : ", paste(range(raw$Year), collapse = " - "), "\n", sep = "")
  cat("status table:\n")
  print(table(raw$Status, useNA = "ifany"))
  cat("\n--- sessionInfo() ---\n")
  print(sessionInfo())
}, file = file.path(out_p, "01_raw_inspection.txt"))

# ------------------------------------------------------------------------------
# 2. Standardise column names
# ------------------------------------------------------------------------------
name_map <- c(
  "Country"                         = "country",
  "Year"                            = "year",
  "Status"                          = "status",
  "Life expectancy"                 = "life_expectancy",
  "Adult Mortality"                 = "adult_mortality",
  "infant deaths"                   = "infant_deaths",
  "Alcohol"                         = "alcohol",
  "percentage expenditure"          = "percentage_expenditure",
  "Hepatitis B"                     = "hepatitis_b",
  "Measles"                         = "measles",
  "BMI"                             = "bmi",
  "under-five deaths"               = "under_five_deaths",
  "Polio"                           = "polio",
  "Total expenditure"               = "total_expenditure",
  "Diphtheria"                      = "diphtheria",
  "HIV/AIDS"                        = "hiv_aids",
  "GDP"                             = "gdp",
  "Population"                      = "population",
  "thinness  1-19 years"            = "thinness_1_19",
  "thinness 5-9 years"              = "thinness_5_9",
  "Income composition of resources" = "income_composition",
  "Schooling"                       = "schooling"
)

# Trim whitespace then apply map (imported names already trimmed by check.names=FALSE
# but some have trailing spaces — strip first)
names(raw) <- str_squish(names(raw))
# After squish, "thinness  1-19 years" becomes "thinness 1-19 years"
name_map2 <- name_map
names(name_map2) <- str_squish(names(name_map))
new_names <- unname(name_map2[names(raw)])
if (any(is.na(new_names))) {
  stop("Unmapped columns: ", paste(names(raw)[is.na(new_names)], collapse = ", "))
}
names(raw) <- new_names

df <- raw
df$country <- str_squish(df$country)
df$status  <- factor(df$status, levels = c("Developing", "Developed"))
df$year    <- as.integer(df$year)

num_cols <- setdiff(names(df)[sapply(df, is.numeric)], "year")

capture.output({
  cat("============================================================\n")
  cat("SECTION 2. COLUMN STANDARDISATION\n")
  cat("============================================================\n\n")
  cat("Rationale:\n")
  cat("  Raw headers contain leading/trailing spaces (e.g. 'Life expectancy ',\n")
  cat("  ' BMI ', 'thinness  1-19 years'). These break programmatic selection\n")
  cat("  and are not valid snake_case identifiers. We strip whitespace and\n")
  cat("  rename every column to a stable, lowercase, underscore-separated name.\n\n")
  cat("--- Mapping ---\n")
  print(data.frame(original = names(name_map2), cleaned = unname(name_map2),
                   row.names = NULL))
  cat("\n--- Cleaned structure ---\n")
  str(df)
  cat("\nNumeric analysis columns:\n")
  print(num_cols)
}, file = file.path(out_p, "02_column_standardisation.txt"))

# ------------------------------------------------------------------------------
# 3. Completeness, duplicates, structural checks
# ------------------------------------------------------------------------------
na_n   <- colSums(is.na(df))
na_pct <- round(100 * na_n / nrow(df), 2)
miss_tbl <- data.frame(
  variable      = names(na_n),
  n_missing     = as.integer(na_n),
  pct_missing   = as.numeric(na_pct),
  n_complete    = nrow(df) - as.integer(na_n),
  type          = sapply(df, function(x) class(x)[1]),
  row.names     = NULL
)
miss_tbl <- miss_tbl[order(-miss_tbl$n_missing), ]
write.csv(miss_tbl, file.path(out_p, "missingness_table.csv"), row.names = FALSE)

n_dup_full <- sum(duplicated(df))
n_dup_key  <- sum(duplicated(df[, c("country", "year")]))
n_countries <- n_distinct(df$country)
years_per   <- df %>% count(country, name = "n_years")
incomplete_panels <- years_per %>% filter(n_years < 16)

# Countries with ALL life expectancy missing
le_all_na <- df %>%
  group_by(country) %>%
  summarise(n = n(), n_le_na = sum(is.na(life_expectancy)), .groups = "drop") %>%
  filter(n_le_na == n)

# Rows missing the outcome
le_na_rows <- df %>% filter(is.na(life_expectancy)) %>%
  select(country, year, status, life_expectancy, adult_mortality, population, gdp)

# Country-level complete absence for high-missing columns
all_missing_by_country <- function(v) {
  df %>%
    group_by(country, status) %>%
    summarise(n = n(), n_na = sum(is.na(.data[[v]])), .groups = "drop") %>%
    filter(n_na == n) %>%
    mutate(variable = v)
}
high_miss_vars <- c("population", "hepatitis_b", "gdp", "alcohol",
                    "total_expenditure", "income_composition", "schooling")
all_miss_list <- bind_rows(lapply(high_miss_vars, all_missing_by_country))
write.csv(all_miss_list, file.path(out_p, "countries_all_missing.csv"), row.names = FALSE)

capture.output({
  cat("============================================================\n")
  cat("SECTION 3. COMPLETENESS, DUPLICATES, PANEL STRUCTURE\n")
  cat("============================================================\n\n")
  cat("Exact duplicate rows          : ", n_dup_full, "\n", sep = "")
  cat("Duplicate country-year keys   : ", n_dup_key, "\n", sep = "")
  cat("Distinct countries            : ", n_countries, "\n", sep = "")
  cat("Expected balanced panel size  : ", n_countries, " x 16 = ", n_countries * 16, "\n", sep = "")
  cat("Observed rows                 : ", nrow(df), "\n", sep = "")
  cat("Shortfall                     : ", n_countries * 16 - nrow(df), "\n\n", sep = "")
  cat("--- Year-coverage distribution ---\n")
  print(table(years_per$n_years))
  cat("\nCountries with fewer than 16 years:\n")
  print(as.data.frame(incomplete_panels), row.names = FALSE)
  cat("\n--- Missingness ranked ---\n")
  print(miss_tbl, row.names = FALSE)
  cat("\nTotal missing cells : ", sum(na_n),
      "  (", round(100 * sum(na_n) / (nrow(df) * ncol(df)), 2), "% of the matrix)\n", sep = "")
  cat("Complete-case rows  : ", sum(complete.cases(df)),
      "  (", round(100 * mean(complete.cases(df)), 1), "%)\n\n", sep = "")
  cat("--- Rows with missing life_expectancy (outcome) ---\n")
  print(as.data.frame(le_na_rows), row.names = FALSE)
  cat("\nThese 10 rows belong to 10 micro-states / territories that have NO\n")
  cat("life-expectancy record in any year. They cannot contribute to an\n")
  cat("outcome-oriented analysis and will be removed.\n\n")
  cat("--- Countries with a variable entirely unobserved ---\n")
  print(as.data.frame(all_miss_list %>% count(variable, name = "n_countries")), row.names = FALSE)
}, file = file.path(out_p, "03_completeness.txt"))

# Missingness bar
p_miss <- ggplot(miss_tbl %>% filter(n_missing > 0),
                 aes(x = reorder(variable, pct_missing), y = pct_missing)) +
  geom_col(fill = accent_navy, width = 0.72) +
  geom_text(aes(label = paste0(n_missing, " (", pct_missing, "%)")),
            hjust = -0.05, size = 3.1, colour = "#1A202C") +
  coord_flip(clip = "off") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.28)),
                     labels = function(x) paste0(x, "%")) +
  labs(title = "Missingness by Variable",
       subtitle = "WHO Life Expectancy panel, 2000-2015 (n = 2,938 country-years)",
       x = NULL, y = "Percent of rows missing",
       caption = "Population (22.2%) and Hepatitis B (18.8%) dominate the missingness profile.")
save_plot("01_missingness_bars.png", p_miss, w = 10, h = 6.4)

# Missingness matrix (ordered by country then year)
miss_mat <- df %>%
  mutate(row_id = row_number()) %>%
  select(row_id, all_of(names(df)[sapply(df, function(x) any(is.na(x)))])) %>%
  pivot_longer(-row_id, names_to = "variable", values_to = "value") %>%
  mutate(is_missing = is.na(value))

p_miss_heat <- ggplot(miss_mat, aes(x = variable, y = row_id, fill = is_missing)) +
  geom_raster() +
  scale_fill_manual(values = c("FALSE" = "#E8EEF7", "TRUE" = "#C0392B"),
                    labels = c("Observed", "Missing"), name = NULL) +
  scale_y_reverse(expand = c(0, 0)) +
  labs(title = "Missingness Matrix (row order = file order)",
       subtitle = "Red cells are missing. Vertical bands indicate systematically incomplete variables.",
       x = NULL, y = "Row index") +
  theme(axis.text.x = element_text(angle = 45, hjust = 1, size = 8),
        axis.text.y = element_text(size = 7))
save_plot("02_missingness_matrix.png", p_miss_heat, w = 11, h = 7)

# Status composition
p_status <- df %>%
  count(status) %>%
  mutate(pct = n / sum(n),
         lab = paste0(status, "\n", n, " (", percent(pct, accuracy = 0.1), ")")) %>%
  ggplot(aes(x = "", y = n, fill = status)) +
  geom_col(width = 1, colour = "white") +
  coord_polar(theta = "y") +
  scale_fill_manual(values = status_cols) +
  labs(title = "Development Status Mix",
       subtitle = "Country-year observations, not unique countries",
       fill = "Status", x = NULL, y = NULL) +
  theme(axis.text = element_blank(), panel.grid = element_blank())
save_plot("03_status_mix.png", p_status, w = 7.5, h = 6)

# ------------------------------------------------------------------------------
# 4. Domain / integrity checks BEFORE imputation
# ------------------------------------------------------------------------------
integrity <- df %>%
  mutate(
    infant_gt_u5      = !is.na(infant_deaths) & !is.na(under_five_deaths) &
                          infant_deaths > under_five_deaths,
    polio_oor         = !is.na(polio) & (polio < 0 | polio > 100),
    hep_oor           = !is.na(hepatitis_b) & (hepatitis_b < 0 | hepatitis_b > 100),
    dip_oor           = !is.na(diphtheria) & (diphtheria < 0 | diphtheria > 100),
    bmi_oor           = !is.na(bmi) & (bmi < 10 | bmi > 80),
    le_oor            = !is.na(life_expectancy) & (life_expectancy < 30 | life_expectancy > 90),
    schooling_oor     = !is.na(schooling) & (schooling < 0 | schooling > 25),
    income_oor        = !is.na(income_composition) & (income_composition < 0 | income_composition > 1),
    alcohol_neg       = !is.na(alcohol) & alcohol < 0,
    pop_nonpos        = !is.na(population) & population <= 0,
    gdp_nonpos        = !is.na(gdp) & gdp <= 0,
    # Implausible year-to-year population jumps (> 5x or < 1/5) within a country
  )

# Population jump diagnostic
pop_jumps <- df %>%
  arrange(country, year) %>%
  group_by(country) %>%
  mutate(prev_pop = lag(population),
         ratio = population / prev_pop) %>%
  ungroup() %>%
  filter(!is.na(ratio), is.finite(ratio), (ratio > 5 | ratio < 0.2)) %>%
  select(country, year, status, population, prev_pop, ratio)

gdp_jumps <- df %>%
  arrange(country, year) %>%
  group_by(country) %>%
  mutate(prev = lag(gdp), ratio = gdp / prev) %>%
  ungroup() %>%
  filter(!is.na(ratio), is.finite(ratio), (ratio > 8 | ratio < 1/8)) %>%
  select(country, year, gdp, prev, ratio)

# Low immunization values that look like truncated two-digit numbers (1-9)
suspect_imm <- df %>%
  filter((!is.na(polio) & polio > 0 & polio < 10) |
           (!is.na(diphtheria) & diphtheria > 0 & diphtheria < 10) |
           (!is.na(hepatitis_b) & hepatitis_b > 0 & hepatitis_b < 10)) %>%
  select(country, year, polio, diphtheria, hepatitis_b)

write.csv(pop_jumps, file.path(out_p, "population_jumps.csv"), row.names = FALSE)
write.csv(gdp_jumps, file.path(out_p, "gdp_jumps.csv"), row.names = FALSE)

capture.output({
  cat("============================================================\n")
  cat("SECTION 4. DATA INTEGRITY / DOMAIN CHECKS\n")
  cat("============================================================\n\n")
  cat("infant_deaths > under_five_deaths : ", sum(integrity$infant_gt_u5, na.rm = TRUE), "\n", sep = "")
  cat("Polio outside [0, 100]            : ", sum(integrity$polio_oor, na.rm = TRUE), "\n", sep = "")
  cat("Hepatitis B outside [0, 100]      : ", sum(integrity$hep_oor, na.rm = TRUE), "\n", sep = "")
  cat("Diphtheria outside [0, 100]       : ", sum(integrity$dip_oor, na.rm = TRUE), "\n", sep = "")
  cat("BMI outside [10, 80]              : ", sum(integrity$bmi_oor, na.rm = TRUE), "\n", sep = "")
  cat("Life expectancy outside [30, 90]  : ", sum(integrity$le_oor, na.rm = TRUE), "\n", sep = "")
  cat("Schooling outside [0, 25]         : ", sum(integrity$schooling_oor, na.rm = TRUE), "\n", sep = "")
  cat("Income composition outside [0, 1] : ", sum(integrity$income_oor, na.rm = TRUE), "\n", sep = "")
  cat("Negative alcohol                  : ", sum(integrity$alcohol_neg, na.rm = TRUE), "\n", sep = "")
  cat("Non-positive population           : ", sum(integrity$pop_nonpos, na.rm = TRUE), "\n", sep = "")
  cat("Non-positive GDP                  : ", sum(integrity$gdp_nonpos, na.rm = TRUE), "\n\n", sep = "")
  cat("Population year-to-year jumps (>5x or <0.2x): ", nrow(pop_jumps), "\n", sep = "")
  cat("GDP year-to-year jumps (>8x or <0.125x)     : ", nrow(gdp_jumps), "\n\n", sep = "")
  cat("These jumps are a documented quality defect of the public extract:\n")
  cat("population and GDP were merged from UN sources with inconsistent units\n")
  cat("and truncated values (e.g. Afghanistan 2015 = 33.7M vs 2014 = 327,582).\n")
  cat("They are NOT true demographic shocks. Treatment is described in Section 6.\n\n")
  cat("Immunization values in (0, 10) — possible truncated percentages:\n")
  cat("  n rows = ", nrow(suspect_imm), "\n", sep = "")
  print(head(as.data.frame(suspect_imm), 12), row.names = FALSE)
  cat("\nDecision: leave immunization values as published. Recoding 6 -> 60 would\n")
  cat("be speculative without the original WHO microdata. We flag them instead.\n")
}, file = file.path(out_p, "04_integrity.txt"))

# ------------------------------------------------------------------------------
# 5. Descriptive statistics on the RAW numeric frame
# ------------------------------------------------------------------------------
desc_raw <- lapply(num_cols, function(v) {
  x <- df[[v]]
  x_ok <- x[!is.na(x)]
  qs <- quantile(x_ok, probs = c(0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99), names = FALSE)
  data.frame(
    variable = v,
    n        = length(x_ok),
    n_miss   = sum(is.na(x)),
    mean     = mean(x_ok),
    sd       = sd(x_ok),
    min      = min(x_ok),
    p01      = qs[1], p05 = qs[2], q1 = qs[3], median = qs[4],
    q3       = qs[5], p95 = qs[6], p99 = qs[7],
    max      = max(x_ok),
    iqr      = IQR(x_ok),
    skew     = {
      m <- mean(x_ok); s <- sd(x_ok)
      if (s == 0) 0 else mean((x_ok - m)^3) / s^3
    },
    kurtosis = {
      m <- mean(x_ok); s <- sd(x_ok)
      if (s == 0) 0 else mean((x_ok - m)^4) / s^4
    }
  )
}) %>% bind_rows()
desc_raw_round <- desc_raw
numish <- sapply(desc_raw_round, is.numeric)
desc_raw_round[numish] <- lapply(desc_raw_round[numish], function(z) round(z, 3))
write.csv(desc_raw_round, file.path(out_p, "descriptive_raw.csv"), row.names = FALSE)

# Status-stratified life expectancy
le_by_status <- df %>%
  filter(!is.na(life_expectancy)) %>%
  group_by(status) %>%
  summarise(
    n = n(),
    mean = mean(life_expectancy),
    sd = sd(life_expectancy),
    min = min(life_expectancy),
    q1 = quantile(life_expectancy, 0.25),
    median = median(life_expectancy),
    q3 = quantile(life_expectancy, 0.75),
    max = max(life_expectancy),
    .groups = "drop"
  )
write.csv(le_by_status, file.path(out_p, "le_by_status_raw.csv"), row.names = FALSE)

capture.output({
  cat("============================================================\n")
  cat("SECTION 5. DESCRIPTIVE STATISTICS (RAW, COMPLETE CASES PER VAR)\n")
  cat("============================================================\n\n")
  print(as.data.frame(desc_raw_round), row.names = FALSE)
  cat("\n--- Life expectancy by development status ---\n")
  print(as.data.frame(le_by_status), row.names = FALSE)
}, file = file.path(out_p, "05_descriptive_raw.txt"))

# ------------------------------------------------------------------------------
# 6. Missing-value treatment
# ------------------------------------------------------------------------------
# Strategy (documented in the report):
#   A. Drop 10 rows with missing life_expectancy (and their twin adult_mortality NAs).
#   B. For every numeric covariate, interpolate linearly within country across year
#      (rule = 2: constant extrapolation to the ends). This respects the panel.
#   C. If a country has ZERO observed values for a covariate, fill with the
#      status-specific median of that covariate (MAR given development status).
#   D. Any residual NAs (should be none) filled with the global median.
#   E. Create missingness indicators for the two highest-missing fields
#      (population, hepatitis_b) so downstream models can test MNAR.

df_pre <- df  # keep a copy for before/after charts

n_before <- nrow(df)
df <- df %>% filter(!is.na(life_expectancy))
n_dropped_le <- n_before - nrow(df)

# Missingness flags (computed on the analysis sample, before fill)
df <- df %>%
  mutate(
    flag_pop_missing = as.integer(is.na(population)),
    flag_hep_missing = as.integer(is.na(hepatitis_b)),
    flag_gdp_missing = as.integer(is.na(gdp))
  )

impute_cols <- setdiff(num_cols, "life_expectancy")

# Within-country interpolation
interp_one <- function(x, yr) {
  ok <- !is.na(x)
  if (sum(ok) == 0) return(x)
  if (sum(ok) == 1) return(rep(x[ok][1], length(x)))
  approx(x = yr[ok], y = x[ok], xout = yr, rule = 2)$y
}

df <- df %>%
  arrange(country, year) %>%
  group_by(country) %>%
  mutate(across(all_of(impute_cols),
                ~ interp_one(.x, year),
                .names = "{.col}")) %>%
  ungroup()

n_na_after_interp <- colSums(is.na(df[, impute_cols, drop = FALSE]))

# Status-specific median fill for countries that never observed the variable
status_medians <- df %>%
  group_by(status) %>%
  summarise(across(all_of(impute_cols), ~ median(.x, na.rm = TRUE)), .groups = "drop")

for (v in impute_cols) {
  for (st in levels(df$status)) {
    med <- status_medians[[v]][status_medians$status == st]
    idx <- df$status == st & is.na(df[[v]])
    df[[v]][idx] <- med
  }
}

n_na_after_status <- colSums(is.na(df[, impute_cols, drop = FALSE]))

# Global median residual safety net
for (v in impute_cols) {
  if (any(is.na(df[[v]]))) {
    df[[v]][is.na(df[[v]])] <- median(df[[v]], na.rm = TRUE)
  }
}

# Adult mortality was missing only on the 10 dropped rows; confirm
stopifnot(sum(is.na(df$life_expectancy)) == 0)
stopifnot(all(colSums(is.na(df[, num_cols, drop = FALSE])) == 0))

capture.output({
  cat("============================================================\n")
  cat("SECTION 6. MISSING-VALUE TREATMENT\n")
  cat("============================================================\n\n")
  cat("Step A — drop rows with missing outcome\n")
  cat("  rows before : ", n_before, "\n", sep = "")
  cat("  rows dropped: ", n_dropped_le, "\n", sep = "")
  cat("  rows after  : ", nrow(df), "\n\n", sep = "")
  cat("Step B — within-country linear interpolation (approx, rule = 2)\n")
  cat("  Remaining NAs after interpolation:\n")
  print(n_na_after_interp[n_na_after_interp > 0])
  cat("\nStep C — status-specific median for never-observed country series\n")
  cat("  Remaining NAs after status median:\n")
  print(n_na_after_status[n_na_after_status > 0])
  cat("\nStep D — global median safety net applied where needed.\n")
  cat("Step E — binary missingness flags retained for population, hepatitis_b, GDP.\n\n")
  cat("Flag prevalences (analysis sample):\n")
  cat("  flag_pop_missing : ", mean(df$flag_pop_missing), "\n", sep = "")
  cat("  flag_hep_missing : ", mean(df$flag_hep_missing), "\n", sep = "")
  cat("  flag_gdp_missing : ", mean(df$flag_gdp_missing), "\n\n", sep = "")
  cat("Missing cells among numeric analysis columns after treatment: ",
      sum(is.na(df[, num_cols])), "\n", sep = "")
  cat("\nJustification (MAR / panel structure):\n")
  cat("  Alcohol is systematically missing in 2015 (reporting lag) — interpolation\n")
  cat("  from 2014 is more credible than a global mean. Hepatitis B and GDP are\n")
  cat("  missing in clusters of poorer statistical systems; conditioning on\n")
  cat("  development status is a transparent MAR assumption. Complete-case\n")
  cat("  analysis would discard ~44% of rows and bias the sample toward countries\n")
  cat("  with stronger vital-registration systems.\n")
}, file = file.path(out_p, "06_imputation.txt"))

# Before/after density for a few heavily imputed variables
cmp_long <- bind_rows(
  df_pre %>%
    filter(!is.na(life_expectancy)) %>%
    select(hepatitis_b, gdp, alcohol, population, schooling) %>%
    mutate(stage = "Before imputation (observed only)") %>%
    pivot_longer(-stage, names_to = "variable", values_to = "value") %>%
    filter(!is.na(value)),
  df %>%
    select(hepatitis_b, gdp, alcohol, population, schooling) %>%
    mutate(stage = "After imputation (full sample)") %>%
    pivot_longer(-stage, names_to = "variable", values_to = "value")
)

p_impute <- ggplot(cmp_long, aes(x = value, colour = stage, fill = stage)) +
  geom_density(alpha = 0.25, linewidth = 0.7) +
  facet_wrap(~ variable, scales = "free", ncol = 2) +
  scale_colour_manual(values = c("#C0392B", "#1B4F72")) +
  scale_fill_manual(values = c("#C0392B", "#1B4F72")) +
  labs(title = "Distributional Impact of Imputation",
       subtitle = "Observed-only densities versus the completed analysis sample",
       x = "Value", y = "Density", colour = NULL, fill = NULL)
save_plot("04_imputation_density.png", p_impute, w = 11, h = 7.2)

# ------------------------------------------------------------------------------
# 7. Outlier detection
# ------------------------------------------------------------------------------
iqr_flags <- function(x) {
  q <- quantile(x, c(0.25, 0.75), names = FALSE)
  i <- q[2] - q[1]
  lo <- q[1] - 1.5 * i
  hi <- q[2] + 1.5 * i
  list(lo = lo, hi = hi, n = sum(x < lo | x > hi), pct = mean(x < lo | x > hi))
}
z_flags <- function(x, k = 3) {
  z <- as.numeric(scale(x))
  list(n = sum(abs(z) > k), pct = mean(abs(z) > k))
}

outlier_tbl <- lapply(num_cols, function(v) {
  x <- df[[v]]
  iq <- iqr_flags(x)
  z3 <- z_flags(x, 3)
  data.frame(
    variable = v,
    iqr_low = iq$lo, iqr_high = iq$hi,
    n_iqr = iq$n, pct_iqr = round(100 * iq$pct, 2),
    n_z3 = z3$n, pct_z3 = round(100 * z3$pct, 2),
    skew = round({
      m <- mean(x); s <- sd(x)
      if (s == 0) 0 else mean((x - m)^3) / s^3
    }, 3)
  )
}) %>% bind_rows()
write.csv(outlier_tbl, file.path(out_p, "outlier_table.csv"), row.names = FALSE)

# Variables we WINSORIZE at the 1st/99th percentile:
#   - Bounded-but-noisy continuous covariates where extreme tails are
#     more likely to be measurement artefacts than scientifically meaningful
#     maxima: bmi, alcohol, total_expenditure, thinness_*, income_composition
# Variables we DO NOT winsorize:
#   - Counts / sizes driven by India, China, Nigeria (infant_deaths, measles,
#     population, under_five_deaths) — genuine scale differences.
#   - gdp, percentage_expenditure — heavy right tail is real (high-income states).
#   - life_expectancy, adult_mortality, hiv_aids, schooling — scientifically
#     meaningful extremes (e.g. HIV crisis in southern Africa).
# Special handling:
#   - population / gdp year-to-year jumps: replace a value with the
#     within-country median if |log-ratio| to both neighbours exceeds log(5).

winsor_vars <- c("bmi", "alcohol", "total_expenditure",
                 "thinness_1_19", "thinness_5_9", "income_composition")

winsor01 <- function(x) {
  qs <- quantile(x, c(0.01, 0.99), names = FALSE)
  pmin(pmax(x, qs[1]), qs[2])
}

df_pre_out <- df

df <- df %>%
  mutate(across(all_of(winsor_vars), winsor01, .names = "{.col}"))

# Repair implausible population / GDP spikes using a robust within-country filter
repair_spikes <- function(x, thresh = log(5)) {
  n <- length(x)
  if (n < 3) return(x)
  lx <- log(pmax(x, 1e-9))
  out <- x
  med <- median(x, na.rm = TRUE)
  for (i in seq_len(n)) {
    neigh <- c(if (i > 1) lx[i - 1], if (i < n) lx[i + 1])
    if (all(abs(lx[i] - neigh) > thresh)) out[i] <- med
  }
  out
}

df <- df %>%
  group_by(country) %>%
  mutate(
    population = repair_spikes(population),
    gdp        = repair_spikes(gdp)
  ) %>%
  ungroup()

capture.output({
  cat("============================================================\n")
  cat("SECTION 7. OUTLIER DETECTION AND TREATMENT\n")
  cat("============================================================\n\n")
  cat("Tukey IQR (k = 1.5) and |z| > 3 counts on the imputed analysis sample:\n\n")
  print(as.data.frame(outlier_tbl), row.names = FALSE)
  cat("\nWinsorized at the 1st/99th percentile:\n  ",
      paste(winsor_vars, collapse = ", "), "\n\n", sep = "")
  cat("Not winsorized (domain rationale): infant_deaths, under_five_deaths,\n")
  cat("measles, population, gdp, percentage_expenditure, life_expectancy,\n")
  cat("adult_mortality, hiv_aids, schooling, immunization coverages.\n\n")
  cat("Additional spike repair on population and GDP: a within-country point\n")
  cat("whose log-value differs from BOTH neighbours by more than log(5) is\n")
  cat("replaced by the country median. This targets the known unit-mixing bug\n")
  cat("without flattening genuine growth.\n")
}, file = file.path(out_p, "07_outliers.txt"))

# Boxplots of key variables by status
box_vars <- c("life_expectancy", "adult_mortality", "schooling",
              "bmi", "alcohol", "hiv_aids", "income_composition", "polio")
box_long <- df %>%
  select(status, all_of(box_vars)) %>%
  pivot_longer(-status, names_to = "variable", values_to = "value")

p_box <- ggplot(box_long, aes(x = status, y = value, fill = status)) +
  geom_boxplot(outlier.alpha = 0.35, width = 0.62, linewidth = 0.35) +
  facet_wrap(~ variable, scales = "free_y", ncol = 4) +
  scale_fill_manual(values = status_cols) +
  labs(title = "Distributions by Development Status (post-cleaning)",
       subtitle = "Boxes show the IQR; whiskers extend to 1.5 x IQR",
       x = NULL, y = NULL, fill = "Status")
save_plot("05_boxplots_by_status.png", p_box, w = 12, h = 7.2)

# Dedicated life-expectancy and GDP boxplots for the report narrative
p_le_box <- ggplot(df, aes(x = status, y = life_expectancy, fill = status)) +
  geom_violin(alpha = 0.35, colour = NA) +
  geom_boxplot(width = 0.18, outlier.shape = 21, outlier.size = 1.6) +
  scale_fill_manual(values = status_cols) +
  labs(title = "Life Expectancy by Development Status",
       subtitle = paste0("Analysis sample, n = ", nrow(df), " country-years"),
       x = NULL, y = "Life expectancy (years)", fill = "Status")
save_plot("06_le_violin.png", p_le_box, w = 8.5, h = 6)

# ------------------------------------------------------------------------------
# 8. Transformations, normalisation, encoding
# ------------------------------------------------------------------------------
# Log1p for right-skewed size / count / money variables
log_vars <- c("gdp", "population", "measles", "infant_deaths",
              "under_five_deaths", "percentage_expenditure", "hiv_aids")

df <- df %>%
  mutate(across(all_of(log_vars), ~ log1p(.x), .names = "log_{.col}"))

# Z-score (standardisation) of continuous predictors that will enter a model
z_vars <- c("life_expectancy", "adult_mortality", "alcohol", "hepatitis_b",
            "bmi", "polio", "total_expenditure", "diphtheria",
            "thinness_1_19", "thinness_5_9", "income_composition", "schooling",
            "log_gdp", "log_population", "log_measles", "log_infant_deaths",
            "log_under_five_deaths", "log_percentage_expenditure", "log_hiv_aids")

df <- df %>%
  mutate(across(all_of(z_vars), ~ as.numeric(scale(.x)), .names = "z_{.col}"))

# Min-max [0, 1] alternative (kept for illustration; z-scores are the default)
minmax <- function(x) {
  r <- range(x, na.rm = TRUE)
  if (diff(r) == 0) return(rep(0, length(x)))
  (x - r[1]) / (r[2] - r[1])
}
mm_src <- c("life_expectancy", "adult_mortality", "schooling", "bmi", "alcohol")
df <- df %>%
  mutate(across(all_of(mm_src), minmax, .names = "mm_{.col}"))

# Encoding
#   - status_developed : dummy (Developed = 1)
#   - status remains a factor for grouped EDA
#   - country remains a character/factor identifier (193 levels; one-hot would
#     add 192 columns and is not appropriate at the cleaning stage)
df <- df %>%
  mutate(
    status_developed = as.integer(status == "Developed"),
    country_f        = factor(country)
  )

# Year as a centred continuous trend (year_c = year - 2007.5)
df <- df %>% mutate(year_c = year - 2007.5)

capture.output({
  cat("============================================================\n")
  cat("SECTION 8. TRANSFORMATIONS, NORMALISATION, ENCODING\n")
  cat("============================================================\n\n")
  cat("Log1p transforms (right-skewed size / count / money variables):\n  ",
      paste(log_vars, collapse = ", "), "\n\n", sep = "")
  cat("Z-score columns created (mean 0, sd 1):\n  ",
      paste(paste0("z_", z_vars), collapse = ", "), "\n\n", sep = "")
  cat("Min-max [0,1] illustration columns:\n  ",
      paste(paste0("mm_", mm_src), collapse = ", "), "\n\n", sep = "")
  cat("Categorical encoding:\n")
  cat("  status_developed = 1 if Developed, 0 if Developing\n")
  cat("  country retained as an identifier / factor (193 levels).\n")
  cat("  One-hot encoding of country is deliberately NOT applied: it would\n")
  cat("  create a 192-column sparse block that is useless for the EDA goals\n")
  cat("  of this week and would leak country identity into any later model.\n\n")
  cat("year_c = year - 2007.5  (centred time trend)\n\n")
  cat("--- Verification of z-scores (should be ~0 / ~1) ---\n")
  zcheck <- sapply(df %>% select(starts_with("z_")), function(x) c(mean = mean(x), sd = sd(x)))
  print(round(zcheck, 6))
  cat("\n--- Encoding check ---\n")
  print(table(df$status, df$status_developed))
  cat("\n--- str() of the modelling-ready frame (selected columns) ---\n")
  str(df %>% select(country, year, status, status_developed, life_expectancy,
                    z_life_expectancy, log_gdp, z_log_gdp, schooling,
                    flag_pop_missing, flag_hep_missing))
}, file = file.path(out_p, "08_transform_encode.txt"))

# Before/after normalisation figure
norm_df <- bind_rows(
  data.frame(stage = "Raw schooling (years)", value = df$schooling),
  data.frame(stage = "Z-score schooling",     value = df$z_schooling),
  data.frame(stage = "Min-max schooling",     value = df$mm_schooling),
  data.frame(stage = "Raw GDP (USD)",         value = df$gdp),
  data.frame(stage = "log1p(GDP)",            value = df$log_gdp),
  data.frame(stage = "Z-score of log1p(GDP)", value = df$z_log_gdp)
)
p_norm <- ggplot(norm_df, aes(x = value)) +
  geom_histogram(bins = 35, fill = accent_navy, colour = "white", linewidth = 0.2) +
  facet_wrap(~ stage, scales = "free", ncol = 3) +
  labs(title = "Effect of Log and Normalisation Transforms",
       subtitle = "Schooling (near-symmetric) versus GDP (heavily right-skewed)",
       x = "Value", y = "Count")
save_plot("07_normalization.png", p_norm, w = 11.5, h = 6.8)

# ------------------------------------------------------------------------------
# 9. Exploratory analysis
# ------------------------------------------------------------------------------
# 9a. Univariate life expectancy
p_le_hist <- ggplot(df, aes(x = life_expectancy, fill = status)) +
  geom_histogram(aes(y = after_stat(density)), bins = 32,
                 position = "identity", alpha = 0.45, colour = "white") +
  geom_density(aes(colour = status), linewidth = 0.9, fill = NA) +
  scale_fill_manual(values = status_cols) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Life-Expectancy Distribution",
       subtitle = "Developed countries concentrate tightly near 80 years; developing countries are left-skewed",
       x = "Life expectancy at birth (years)", y = "Density", fill = "Status", colour = "Status")
save_plot("08_le_histogram.png", p_le_hist, w = 10, h = 6)

# 9b. Time trend
trend <- df %>%
  group_by(year, status) %>%
  summarise(mean_le = mean(life_expectancy),
            se = sd(life_expectancy) / sqrt(n()),
            .groups = "drop")
p_trend <- ggplot(trend, aes(x = year, y = mean_le, colour = status, fill = status)) +
  geom_ribbon(aes(ymin = mean_le - 1.96 * se, ymax = mean_le + 1.96 * se),
              alpha = 0.15, colour = NA) +
  geom_line(linewidth = 1) +
  geom_point(size = 2) +
  scale_colour_manual(values = status_cols) +
  scale_fill_manual(values = status_cols) +
  scale_x_continuous(breaks = 2000:2015) +
  labs(title = "Mean Life Expectancy over Time",
       subtitle = "Shaded bands are 95% confidence intervals of the annual mean",
       x = "Year", y = "Mean life expectancy (years)", colour = "Status", fill = "Status") +
  theme(axis.text.x = element_text(angle = 45, hjust = 1))
save_plot("09_le_trend.png", p_trend, w = 10.5, h = 6)

# 9c. Correlation matrix
corr_vars <- c("life_expectancy", "adult_mortality", "infant_deaths",
               "alcohol", "percentage_expenditure", "hepatitis_b", "measles",
               "bmi", "under_five_deaths", "polio", "total_expenditure",
               "diphtheria", "hiv_aids", "gdp", "population",
               "thinness_1_19", "thinness_5_9", "income_composition", "schooling")
cm <- cor(df[, corr_vars], use = "complete.obs")
write.csv(round(cm, 3), file.path(out_p, "correlation_matrix.csv"))

png(file.path(plot_p, "10_correlation_heatmap.png"), width = 1600, height = 1400, res = 160)
corrplot(cm, method = "color", type = "upper",
         tl.col = "#1A202C", tl.cex = 0.72, tl.srt = 45,
         col = colorRampPalette(c("#6B1D1D", "#F4EDEA", "#0F2C59"))(80),
         addCoef.col = "#2D3748", number.cex = 0.55,
         diag = FALSE, title = "",
         mar = c(0, 0, 2, 0))
title("Pearson Correlation Matrix (cleaned analysis sample)",
      col.main = "#0F2C59", cex.main = 1.15, line = 0.6)
dev.off()

# Ranked correlations with life expectancy
le_cor <- sort(cm["life_expectancy", setdiff(colnames(cm), "life_expectancy")])
le_cor_df <- data.frame(variable = names(le_cor),
                        pearson_r = as.numeric(le_cor),
                        row.names = NULL)
write.csv(le_cor_df, file.path(out_p, "le_correlations.csv"), row.names = FALSE)

p_le_cor <- ggplot(le_cor_df, aes(x = reorder(variable, pearson_r), y = pearson_r,
                                  fill = pearson_r > 0)) +
  geom_col(width = 0.72) +
  geom_hline(yintercept = 0, colour = "#4A5568") +
  geom_text(aes(label = sprintf("%+.2f", pearson_r),
                hjust = ifelse(pearson_r > 0, -0.15, 1.15)),
            size = 3.1) +
  coord_flip(clip = "off") +
  scale_fill_manual(values = c("TRUE" = "#1B4F72", "FALSE" = "#C0392B"), guide = "none") +
  scale_y_continuous(limits = c(-1.05, 1.15), breaks = seq(-1, 1, 0.25)) +
  labs(title = "Correlation with Life Expectancy",
       subtitle = "Pearson r on the cleaned analysis sample",
       x = NULL, y = "Pearson correlation")
save_plot("11_le_correlations.png", p_le_cor, w = 10, h = 6.6)

# 9d. Key bivariate scatters
p_school <- ggplot(df, aes(x = schooling, y = life_expectancy, colour = status)) +
  geom_point(alpha = 0.35, size = 1.5) +
  geom_smooth(method = "lm", se = TRUE, linewidth = 0.9) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Schooling and Life Expectancy",
       subtitle = "Ordinary-least-squares fit with 95% confidence band, by status",
       x = "Mean years of schooling", y = "Life expectancy (years)", colour = "Status")
save_plot("12_schooling_scatter.png", p_school, w = 10, h = 6.2)

p_gdp <- ggplot(df, aes(x = gdp, y = life_expectancy, colour = status)) +
  geom_point(alpha = 0.35, size = 1.5) +
  geom_smooth(method = "loess", se = TRUE, linewidth = 0.9, span = 0.6) +
  scale_x_log10(labels = label_number(scale_cut = cut_short_scale())) +
  scale_colour_manual(values = status_cols) +
  labs(title = "GDP per Capita and Life Expectancy (Preston curve)",
       subtitle = "Log-scaled GDP; LOESS smoother. Gains flatten at high income.",
       x = "GDP per capita (current USD, log10)", y = "Life expectancy (years)",
       colour = "Status")
save_plot("13_gdp_preston.png", p_gdp, w = 10, h = 6.2)

p_am <- ggplot(df, aes(x = adult_mortality, y = life_expectancy, colour = status)) +
  geom_point(alpha = 0.35, size = 1.5) +
  geom_smooth(method = "lm", se = TRUE, linewidth = 0.9) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Adult Mortality and Life Expectancy",
       subtitle = "Adult mortality = probability of dying between ages 15 and 60, per 1,000",
       x = "Adult mortality (per 1,000)", y = "Life expectancy (years)", colour = "Status")
save_plot("14_adult_mortality_scatter.png", p_am, w = 10, h = 6.2)

p_hiv <- ggplot(df, aes(x = hiv_aids, y = life_expectancy, colour = status)) +
  geom_point(alpha = 0.4, size = 1.5) +
  scale_x_continuous(trans = "log1p", breaks = c(0, 1, 2, 5, 10, 20, 40)) +
  scale_colour_manual(values = status_cols) +
  labs(title = "HIV/AIDS Deaths and Life Expectancy",
       subtitle = "X-axis is log1p-scaled. The upper tail is almost entirely developing-country observations.",
       x = "HIV/AIDS deaths per 1,000 live births (log1p scale)",
       y = "Life expectancy (years)", colour = "Status")
save_plot("15_hiv_scatter.png", p_hiv, w = 10, h = 6.2)

p_bmi <- ggplot(df, aes(x = bmi, y = life_expectancy, colour = status)) +
  geom_point(alpha = 0.3, size = 1.4) +
  geom_smooth(method = "loess", se = FALSE, linewidth = 0.9) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Mean BMI and Life Expectancy",
       subtitle = "The published BMI field mixes adult and child values and contains a cluster near 50-70",
       x = "BMI (as published)", y = "Life expectancy (years)", colour = "Status")
save_plot("16_bmi_scatter.png", p_bmi, w = 10, h = 6.2)

# 9e. Country rankings (mean 2011-2015 to emphasise recent levels)
recent <- df %>%
  filter(year >= 2011) %>%
  group_by(country, status) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")

top10  <- recent %>% arrange(desc(mean_le)) %>% slice_head(n = 10)
bot10  <- recent %>% arrange(mean_le) %>% slice_head(n = 10)
rank_df <- bind_rows(
  top10 %>% mutate(group = "Highest mean LE, 2011-2015"),
  bot10 %>% mutate(group = "Lowest mean LE, 2011-2015")
)
write.csv(bind_rows(top10 %>% mutate(rank_group = "top10"),
                    bot10 %>% mutate(rank_group = "bottom10")),
          file.path(out_p, "country_rankings.csv"), row.names = FALSE)

p_rank <- ggplot(rank_df, aes(x = reorder(country, mean_le), y = mean_le, fill = status)) +
  geom_col(width = 0.72) +
  geom_text(aes(label = sprintf("%.1f", mean_le)), hjust = -0.08, size = 3) +
  coord_flip(clip = "off") +
  facet_wrap(~ group, scales = "free_y") +
  scale_fill_manual(values = status_cols) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.12))) +
  labs(title = "Highest and Lowest National Life Expectancy",
       subtitle = "Country means over 2011-2015",
       x = NULL, y = "Mean life expectancy (years)", fill = "Status")
save_plot("17_country_rankings.png", p_rank, w = 11.5, h = 6.4)

# 9f. Immunization panel
imm_long <- df %>%
  select(status, hepatitis_b, polio, diphtheria) %>%
  pivot_longer(-status, names_to = "antigen", values_to = "coverage")
p_imm <- ggplot(imm_long, aes(x = coverage, fill = status)) +
  geom_density(alpha = 0.4, colour = NA) +
  facet_wrap(~ antigen, ncol = 3) +
  scale_fill_manual(values = status_cols) +
  labs(title = "Immunization Coverage Distributions",
       subtitle = "Percentage of one-year-olds immunised (HepB3 / Pol3 / DTP3)",
       x = "Coverage (%)", y = "Density", fill = "Status")
save_plot("18_immunization.png", p_imm, w = 11, h = 5.4)

# 9g. Thinness vs income composition
p_thin <- ggplot(df, aes(x = income_composition, y = thinness_1_19, colour = status)) +
  geom_point(alpha = 0.3, size = 1.3) +
  geom_smooth(method = "lm", se = FALSE, linewidth = 0.9) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Child/Adolescent Thinness vs. Human Development",
       subtitle = "Income composition of resources is the UNDP HDI income index (0-1)",
       x = "Income composition of resources",
       y = "Thinness 1-19 years (prevalence)", colour = "Status")
save_plot("19_thinness_hdi.png", p_thin, w = 10, h = 6)

# ------------------------------------------------------------------------------
# 10. Inferential snapshots (still "preliminary")
# ------------------------------------------------------------------------------
tt_le <- t.test(life_expectancy ~ status, data = df)
tt_sch <- t.test(schooling ~ status, data = df)
tt_am  <- t.test(adult_mortality ~ status, data = df)

# Simple OLS for interpretation, not prediction
ols <- lm(life_expectancy ~ schooling + log_gdp + adult_mortality +
            hiv_aids + bmi + status_developed + year_c, data = df)
ols_sum <- summary(ols)

# Residual diagnostics
png(file.path(plot_p, "20_ols_diagnostics.png"), width = 1400, height = 1100, res = 150)
par(mfrow = c(2, 2), mar = c(4.2, 4.2, 2.4, 1.2),
    col.main = "#0F2C59", col.lab = "#1A202C")
plot(ols, col = rgb(15, 44, 89, 90, maxColorValue = 255), pch = 16, cex = 0.55)
dev.off()

# Shapiro on a random subset (full n is too large for a meaningful Shapiro)
set.seed(42)
shap <- shapiro.test(sample(df$life_expectancy, 2000))

# Levene-style variance check via var.test (2 groups)
vt <- var.test(life_expectancy ~ status, data = df)

capture.output({
  cat("============================================================\n")
  cat("SECTION 10. PRELIMINARY INFERENCE\n")
  cat("============================================================\n\n")
  cat("--- Welch two-sample t-test: life_expectancy ~ status ---\n")
  print(tt_le)
  cat("\n--- Welch t-test: schooling ~ status ---\n")
  print(tt_sch)
  cat("\n--- Welch t-test: adult_mortality ~ status ---\n")
  print(tt_am)
  cat("\n--- Variance ratio test (life expectancy by status) ---\n")
  print(vt)
  cat("\n--- Shapiro-Wilk on a n = 2,000 subsample of life expectancy ---\n")
  print(shap)
  cat("\n--- OLS: life_expectancy ~ schooling + log_gdp + adult_mortality +\n")
  cat("          hiv_aids + bmi + status_developed + year_c ---\n")
  print(ols_sum)
  cat("\nNote: this OLS is an interpretive device, not a causal model.\n")
  cat("Country-level clustering, reverse causality (health -> GDP) and\n")
  cat("omitted regional effects are all present. Coefficients describe\n")
  cat("conditional associations in the cleaned 2000-2015 panel.\n")
}, file = file.path(out_p, "10_inference.txt"))

# Coefficient plot
coef_df <- data.frame(
  term  = names(coef(ols)),
  est   = as.numeric(coef(ols)),
  se    = as.numeric(ols_sum$coefficients[, "Std. Error"])
) %>%
  filter(term != "(Intercept)") %>%
  mutate(lo = est - 1.96 * se, hi = est + 1.96 * se)

p_coef <- ggplot(coef_df, aes(x = reorder(term, est), y = est)) +
  geom_hline(yintercept = 0, colour = "#718096", linetype = "dashed") +
  geom_pointrange(aes(ymin = lo, ymax = hi), colour = accent_navy, linewidth = 0.7) +
  coord_flip() +
  labs(title = "OLS Coefficient Estimates (95% CI)",
       subtitle = paste0("R-squared = ", round(ols_sum$r.squared, 3),
                         "   |   n = ", nobs(ols)),
       x = NULL, y = "Coefficient (years of life expectancy)")
save_plot("21_ols_coefficients.png", p_coef, w = 9.5, h = 5.6)

# ------------------------------------------------------------------------------
# 11. Final descriptive tables on the CLEAN sample
# ------------------------------------------------------------------------------
desc_clean <- lapply(num_cols, function(v) {
  x <- df[[v]]
  qs <- quantile(x, probs = c(0.25, 0.5, 0.75), names = FALSE)
  data.frame(
    variable = v, n = length(x),
    mean = mean(x), sd = sd(x),
    min = min(x), q1 = qs[1], median = qs[2], q3 = qs[3], max = max(x)
  )
}) %>% bind_rows()
desc_clean_r <- desc_clean
desc_clean_r[sapply(desc_clean_r, is.numeric)] <-
  lapply(desc_clean_r[sapply(desc_clean_r, is.numeric)], function(z) round(z, 3))
write.csv(desc_clean_r, file.path(out_p, "descriptive_clean.csv"), row.names = FALSE)

le_by_status_c <- df %>%
  group_by(status) %>%
  summarise(n = n(),
            mean = mean(life_expectancy), sd = sd(life_expectancy),
            min = min(life_expectancy), median = median(life_expectancy),
            max = max(life_expectancy), .groups = "drop")
write.csv(le_by_status_c, file.path(out_p, "le_by_status_clean.csv"), row.names = FALSE)

# Yearly global mean
yearly <- df %>%
  group_by(year) %>%
  summarise(n = n(),
            mean_le = mean(life_expectancy),
            mean_le_deving = mean(life_expectancy[status == "Developing"]),
            mean_le_devd   = mean(life_expectancy[status == "Developed"]),
            .groups = "drop")
write.csv(yearly, file.path(out_p, "yearly_means.csv"), row.names = FALSE)

capture.output({
  cat("============================================================\n")
  cat("SECTION 11. CLEAN-SAMPLE SUMMARIES\n")
  cat("============================================================\n\n")
  cat("Analysis sample: ", nrow(df), " rows, ", ncol(df), " columns, ",
      n_distinct(df$country), " countries.\n\n", sep = "")
  cat("--- summary(df) of core columns ---\n")
  print(summary(df %>% select(country, year, status, life_expectancy, adult_mortality,
                              infant_deaths, alcohol, hepatitis_b, bmi, polio,
                              diphtheria, hiv_aids, gdp, population, schooling,
                              income_composition, status_developed)))
  cat("\n--- Descriptive statistics (cleaned numerics) ---\n")
  print(as.data.frame(desc_clean_r), row.names = FALSE)
  cat("\n--- Life expectancy by status (clean) ---\n")
  print(as.data.frame(le_by_status_c), row.names = FALSE)
  cat("\n--- Annual means ---\n")
  print(as.data.frame(yearly), row.names = FALSE)
}, file = file.path(out_p, "11_clean_summaries.txt"))

# ------------------------------------------------------------------------------
# 12. Persist cleaned data + a compact key-metrics file for the Word builder
# ------------------------------------------------------------------------------
write.csv(df, file.path(data_p, "life_expectancy_cleaned.csv"), row.names = FALSE)

# Compact metrics (easy to parse)
metrics <- list(
  n_raw            = n_before,
  n_clean          = nrow(df),
  n_dropped_le     = n_dropped_le,
  n_countries_raw  = n_countries,
  n_countries_clean = n_distinct(df$country),
  n_years          = length(unique(df$year)),
  year_min         = min(df$year),
  year_max         = max(df$year),
  n_developed      = sum(df$status == "Developed"),
  n_developing     = sum(df$status == "Developing"),
  n_countries_developed = n_distinct(df$country[df$status == "Developed"]),
  n_countries_developing = n_distinct(df$country[df$status == "Developing"]),
  miss_cells_raw   = sum(is.na(raw)),
  miss_pct_raw     = 100 * sum(is.na(raw)) / (nrow(raw) * ncol(raw)),
  complete_case_pct = 100 * mean(complete.cases(raw)),
  le_mean          = mean(df$life_expectancy),
  le_sd            = sd(df$life_expectancy),
  le_min           = min(df$life_expectancy),
  le_max           = max(df$life_expectancy),
  le_mean_devd     = mean(df$life_expectancy[df$status == "Developed"]),
  le_mean_deving   = mean(df$life_expectancy[df$status == "Developing"]),
  le_gap           = mean(df$life_expectancy[df$status == "Developed"]) -
                     mean(df$life_expectancy[df$status == "Developing"]),
  tt_le_stat       = unname(tt_le$statistic),
  tt_le_df         = unname(tt_le$parameter),
  tt_le_p          = tt_le$p.value,
  r_schooling      = unname(cm["life_expectancy", "schooling"]),
  r_income         = unname(cm["life_expectancy", "income_composition"]),
  r_adult_mort     = unname(cm["life_expectancy", "adult_mortality"]),
  r_hiv            = unname(cm["life_expectancy", "hiv_aids"]),
  r_bmi            = unname(cm["life_expectancy", "bmi"]),
  r_gdp            = unname(cm["life_expectancy", "gdp"]),
  r_polio          = unname(cm["life_expectancy", "polio"]),
  r_alcohol        = unname(cm["life_expectancy", "alcohol"]),
  r_thinness       = unname(cm["life_expectancy", "thinness_1_19"]),
  ols_r2           = unname(ols_sum$r.squared),
  ols_adj_r2       = unname(ols_sum$adj.r.squared),
  n_pop_jumps      = nrow(pop_jumps),
  n_gdp_jumps      = nrow(gdp_jumps),
  n_iqr_gdp        = outlier_tbl$n_iqr[outlier_tbl$variable == "gdp"],
  n_iqr_measles    = outlier_tbl$n_iqr[outlier_tbl$variable == "measles"],
  shap_p           = shap$p.value,
  top_country      = top10$country[1],
  top_le           = top10$mean_le[1],
  bot_country      = bot10$country[1],
  bot_le           = bot10$mean_le[1]
)
# write as "key=value"
kv <- paste0(names(metrics), "=",
             vapply(metrics, function(z) {
               if (is.numeric(z)) format(z, digits = 8, scientific = FALSE) else as.character(z)
             }, character(1)))
writeLines(kv, file.path(out_p, "key_metrics.txt"))

capture.output({
  cat("============================================================\n")
  cat("SECTION 12. DELIVERABLE FILES\n")
  cat("============================================================\n\n")
  cat("Cleaned CSV : data/processed/life_expectancy_cleaned.csv\n")
  cat("Rows x cols : ", nrow(df), " x ", ncol(df), "\n", sep = "")
  cat("Numeric missing cells remaining (core num_cols): ",
      sum(is.na(df[, num_cols])), "\n", sep = "")
  cat("\nKey metrics written to outputs/key_metrics.txt\n")
}, file = file.path(out_p, "12_export.txt"))

message("Pipeline complete. Analysis sample = ", nrow(df), " x ", ncol(df))
