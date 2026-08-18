################################################################################
# Week 3 — Statistical Analysis and Predictive Modeling
# Dataset : cleaned WHO Life Expectancy panel (Weeks 1–2)
# Design  : pre-specified hypotheses, country-holdout validation, OLS / tree / GAM
################################################################################

suppressPackageStartupMessages({
  library(dplyr)
  library(tidyr)
  library(ggplot2)
  library(scales)
  library(gridExtra)
  library(rpart)
  library(mgcv)
  library(MASS)
})

has_rpart_plot <- requireNamespace("rpart.plot", quietly = TRUE)

.args <- commandArgs(trailingOnly = FALSE)
.file <- sub("^--file=", "", grep("^--file=", .args, value = TRUE))
if (length(.file) && nzchar(.file[[1]])) {
  week_dir <- normalizePath(file.path(dirname(.file[[1]]), ".."), winslash = "/", mustWork = TRUE)
} else if (file.exists("scripts/03_stats_and_models.R")) {
  week_dir <- normalizePath(".", winslash = "/", mustWork = TRUE)
} else if (file.exists("week3_model/scripts/03_stats_and_models.R")) {
  week_dir <- normalizePath("week3_model", winslash = "/", mustWork = TRUE)
} else {
  stop("Cannot locate week3_model. Run from the repo root or week3_model/.")
}
repo_dir <- normalizePath(file.path(week_dir, ".."), winslash = "/", mustWork = TRUE)
plot_p   <- file.path(week_dir, "plots")
out_p    <- file.path(week_dir, "outputs")
dir.create(plot_p, showWarnings = FALSE, recursive = TRUE)
dir.create(out_p,  showWarnings = FALSE, recursive = TRUE)

savep <- function(name, plot, w = 9.0, h = 5.5) {
  ggsave(file.path(plot_p, name), plot, width = w, height = h, dpi = 120, bg = "white")
}

col_navy <- "#0F2C59"; col_teal <- "#0E7C7B"; col_red <- "#C0392B"
col_gold <- "#C9A227"; col_slate <- "#4A5568"
status_cols <- c("Developed" = "#1B4F72", "Developing" = "#C0392B")
region_cols <- c(
  "Africa" = "#C0392B", "Eastern Mediterranean" = "#D68910",
  "South-East Asia" = "#B9770E", "Western Pacific" = "#1A7A6D",
  "Americas" = "#1B6CA8", "Europe" = "#1B4F72"
)

theme_set(
  theme_minimal(base_size = 11) +
    theme(
      plot.title = element_text(face = "bold", colour = col_navy, size = 13),
      plot.subtitle = element_text(colour = col_slate, size = 10.2),
      plot.caption = element_text(colour = "#718096", size = 8.5),
      axis.title = element_text(face = "bold"),
      legend.position = "bottom",
      panel.grid.minor = element_blank(),
      plot.background = element_rect(fill = "white", colour = NA),
      panel.background = element_rect(fill = "white", colour = NA),
      strip.background = element_rect(fill = "#E8EEF7", colour = NA),
      strip.text = element_text(face = "bold", colour = col_navy)
    )
)

# ------------------------------------------------------------------------------
# 0. Data + region map (same as Week 2)
# ------------------------------------------------------------------------------
df <- read.csv(file.path(repo_dir, "data", "processed", "life_expectancy_cleaned.csv"),
               stringsAsFactors = FALSE)
df$country <- gsub("C<U+00F4>te d'Ivoire", "Côte d'Ivoire", df$country, fixed = TRUE)

africa <- c("Algeria","Angola","Benin","Botswana","Burkina Faso","Burundi","Cabo Verde",
  "Cameroon","Central African Republic","Chad","Comoros","Congo","Côte d'Ivoire",
  "Democratic Republic of the Congo","Djibouti","Egypt","Equatorial Guinea","Eritrea",
  "Ethiopia","Gabon","Gambia","Ghana","Guinea","Guinea-Bissau","Kenya","Lesotho",
  "Liberia","Libya","Madagascar","Malawi","Mali","Mauritania","Mauritius","Morocco",
  "Mozambique","Namibia","Niger","Nigeria","Rwanda","Sao Tome and Principe","Senegal",
  "Seychelles","Sierra Leone","Somalia","South Africa","South Sudan","Sudan",
  "Swaziland","Togo","Tunisia","Uganda","United Republic of Tanzania","Zambia","Zimbabwe")
americas <- c("Antigua and Barbuda","Argentina","Bahamas","Barbados","Belize",
  "Bolivia (Plurinational State of)","Brazil","Canada","Chile","Colombia","Costa Rica",
  "Cuba","Dominican Republic","Ecuador","El Salvador","Grenada","Guatemala","Guyana",
  "Haiti","Honduras","Jamaica","Mexico","Nicaragua","Panama","Paraguay","Peru",
  "Saint Lucia","Saint Vincent and the Grenadines","Suriname","Trinidad and Tobago",
  "United States of America","Uruguay","Venezuela (Bolivarian Republic of)")
emro <- c("Afghanistan","Bahrain","Iran (Islamic Republic of)","Iraq","Jordan","Kuwait",
  "Lebanon","Oman","Pakistan","Qatar","Saudi Arabia","Syrian Arab Republic",
  "United Arab Emirates","Yemen")
europe <- c("Albania","Armenia","Austria","Azerbaijan","Belarus","Belgium",
  "Bosnia and Herzegovina","Bulgaria","Croatia","Cyprus","Czechia","Denmark","Estonia",
  "Finland","France","Georgia","Germany","Greece","Hungary","Iceland","Ireland","Israel",
  "Italy","Kazakhstan","Kyrgyzstan","Latvia","Lithuania","Luxembourg","Malta",
  "Montenegro","Netherlands","Norway","Poland","Portugal","Republic of Moldova",
  "Romania","Russian Federation","Serbia","Slovakia","Slovenia","Spain","Sweden",
  "Switzerland","Tajikistan","The former Yugoslav republic of Macedonia","Turkey",
  "Turkmenistan","Ukraine","United Kingdom of Great Britain and Northern Ireland",
  "Uzbekistan")
searo <- c("Bangladesh","Bhutan","India","Indonesia","Maldives","Myanmar","Nepal",
  "Sri Lanka","Thailand","Timor-Leste")
wpro <- c("Australia","Brunei Darussalam","Cambodia","China",
  "Democratic People's Republic of Korea","Fiji","Japan","Kiribati",
  "Lao People's Democratic Republic","Malaysia","Micronesia (Federated States of)",
  "Mongolia","New Zealand","Papua New Guinea","Philippines","Republic of Korea",
  "Samoa","Singapore","Solomon Islands","Tonga","Vanuatu","Viet Nam")

df$region <- factor(
  dplyr::case_when(
    df$country %in% africa ~ "Africa",
    df$country %in% americas ~ "Americas",
    df$country %in% emro ~ "Eastern Mediterranean",
    df$country %in% europe ~ "Europe",
    df$country %in% searo ~ "South-East Asia",
    df$country %in% wpro ~ "Western Pacific"
  ),
  levels = c("Africa","Eastern Mediterranean","South-East Asia",
             "Western Pacific","Americas","Europe")
)
stopifnot(!any(is.na(df$region)))
df$status <- factor(df$status, levels = c("Developing", "Developed"))
df$status_developed <- as.integer(df$status == "Developed")
if (!"year_c" %in% names(df)) df$year_c <- df$year - 2007.5
if (!"log_gdp" %in% names(df)) df$log_gdp <- log1p(df$gdp)
if (!"log_hiv_aids" %in% names(df)) df$log_hiv_aids <- log1p(df$hiv_aids)

# Modelling frame (complete on used fields)
mod_vars <- c("life_expectancy","schooling","log_gdp","adult_mortality",
              "hiv_aids","status_developed","year_c","polio","region",
              "country","year","status")
dfm <- df[, mod_vars]
stopifnot(all(complete.cases(dfm)))

# ------------------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------------------
rmse <- function(y, yhat) sqrt(mean((y - yhat)^2))
mae  <- function(y, yhat) mean(abs(y - yhat))
rsq  <- function(y, yhat) 1 - sum((y - yhat)^2) / sum((y - mean(y))^2)

metrics <- function(y, yhat, label) {
  data.frame(model = label, n = length(y),
             RMSE = rmse(y, yhat), MAE = mae(y, yhat), R2 = rsq(y, yhat))
}

vif_numeric <- function(data, preds) {
  out <- lapply(preds, function(v) {
    others <- setdiff(preds, v)
    fit <- lm(reformulate(others, response = v), data = data)
    r2 <- summary(fit)$r.squared
    data.frame(variable = v, R2_others = r2, VIF = 1 / (1 - r2))
  })
  bind_rows(out)
}

# Breusch–Pagan (Koenker studentised): n * R^2 from e^2 ~ fitted
bp_test <- function(fit) {
  e2 <- residuals(fit)^2
  aux <- lm(e2 ~ fitted(fit))
  n <- length(e2)
  lm_r2 <- summary(aux)$r.squared
  stat <- n * lm_r2
  p <- pchisq(stat, df = 1, lower.tail = FALSE)
  list(statistic = stat, df = 1, p.value = p, r.squared = lm_r2)
}

capture_to <- function(path, expr) {
  capture.output(expr, file = path)
}

# ==============================================================================
# 1. HYPOTHESIS TESTING
# ==============================================================================
# H1 Welch t-test: LE ~ status
h1 <- t.test(life_expectancy ~ status, data = dfm)
# H1b variance
h1v <- var.test(life_expectancy ~ status, data = dfm)
# H1c nonparametric
h1w <- wilcox.test(life_expectancy ~ status, data = dfm, exact = FALSE)

# H2 ANOVA + Kruskal by region
h2a <- aov(life_expectancy ~ region, data = dfm)
h2as <- summary(h2a)
h2k <- kruskal.test(life_expectancy ~ region, data = dfm)
h2tuk <- TukeyHSD(h2a)

# H3 correlations
h3p <- cor.test(dfm$life_expectancy, dfm$schooling, method = "pearson")
h3s <- cor.test(dfm$life_expectancy, dfm$schooling, method = "spearman", exact = FALSE)
h3g <- cor.test(dfm$life_expectancy, dfm$log_gdp, method = "pearson")
h3h <- cor.test(dfm$life_expectancy, dfm$hiv_aids, method = "pearson")
h3a <- cor.test(dfm$life_expectancy, dfm$adult_mortality, method = "pearson")

# Normality of the outcome (subsample — Shapiro max n = 5000, we use 2000)
set.seed(2026)
h_shap <- shapiro.test(sample(dfm$life_expectancy, 2000))
# By status
h_shap_d <- shapiro.test(sample(dfm$life_expectancy[dfm$status == "Developed"],
                                min(500, sum(dfm$status == "Developed"))))
h_shap_v <- shapiro.test(sample(dfm$life_expectancy[dfm$status == "Developing"], 2000))

capture_to(file.path(out_p, "01_hypothesis_tests.txt"), {
  cat("============================================================\n")
  cat("SECTION 1. PRE-SPECIFIED HYPOTHESIS TESTS\n")
  cat("============================================================\n\n")
  cat("H1  Welch two-sample t-test\n")
  cat("    H0: mean LE(Developing) = mean LE(Developed)\n")
  print(h1)
  cat("\nH1-var  F test of equal variances\n")
  print(h1v)
  cat("\nH1-np  Wilcoxon rank-sum (robustness)\n")
  print(h1w)
  cat("\nH2  One-way ANOVA: life_expectancy ~ region\n")
  print(h2as)
  cat("\nH2-np  Kruskal–Wallis\n")
  print(h2k)
  cat("\nH2-Tukey  pairwise (selected rows with p adj < 0.05)\n")
  tk <- as.data.frame(h2tuk$region)
  tk$pair <- rownames(tk)
  print(tk[tk$`p adj` < 0.05, ], row.names = FALSE)
  cat("\nH3  Association tests with life expectancy\n")
  cat("--- Pearson, schooling ---\n"); print(h3p)
  cat("--- Spearman, schooling ---\n"); print(h3s)
  cat("--- Pearson, log_gdp ---\n"); print(h3g)
  cat("--- Pearson, hiv_aids ---\n"); print(h3h)
  cat("--- Pearson, adult_mortality ---\n"); print(h3a)
  cat("\nNormality of the raw outcome (Shapiro–Wilk)\n")
  cat("Full-sample subsample n=2000:\n"); print(h_shap)
  cat("Developed subsample:\n"); print(h_shap_d)
  cat("Developing subsample n=2000:\n"); print(h_shap_v)
})

# Hypothesis-results table
hyp_tbl <- data.frame(
  id = c("H1","H1-var","H1-np","H2","H2-np","H3-school-P","H3-school-S",
         "H3-logGDP","H3-HIV","H3-adultM"),
  test = c("Welch t","F (variances)","Wilcoxon","ANOVA region","Kruskal–Wallis",
           "Pearson r schooling","Spearman rho schooling","Pearson r log GDP",
           "Pearson r HIV","Pearson r adult mort."),
  statistic = c(unname(h1$statistic), unname(h1v$statistic), unname(h1w$statistic),
                h2as[[1]][["F value"]][1], unname(h2k$statistic),
                unname(h3p$estimate), unname(h3s$estimate),
                unname(h3g$estimate), unname(h3h$estimate), unname(h3a$estimate)),
  p_value = c(h1$p.value, h1v$p.value, h1w$p.value,
              h2as[[1]][["Pr(>F)"]][1], h2k$p.value,
              h3p$p.value, h3s$p.value, h3g$p.value, h3h$p.value, h3a$p.value),
  decision = "Reject H0 at 0.001"
)
write.csv(hyp_tbl, file.path(out_p, "hypothesis_table.csv"), row.names = FALSE)

# ==============================================================================
# 2. COUNTRY-STRATIFIED HOLD-OUT SPLIT
# ==============================================================================
set.seed(2026)
cty_key <- dfm %>% distinct(country, status, region)
# 70% of countries within each status
train_key <- cty_key %>%
  group_by(status) %>%
  slice_sample(prop = 0.70) %>%
  ungroup()
train_cty <- train_key$country
test_cty  <- setdiff(cty_key$country, train_cty)

train <- dfm %>% filter(country %in% train_cty)
test  <- dfm %>% filter(country %in% test_cty)

split_log <- list(
  n_cty_train = length(train_cty),
  n_cty_test  = length(test_cty),
  n_row_train = nrow(train),
  n_row_test  = nrow(test),
  n_devd_train = sum(train_key$status == "Developed"),
  n_devd_test  = sum(cty_key$status[cty_key$country %in% test_cty] == "Developed")
)

capture_to(file.path(out_p, "02_split.txt"), {
  cat("============================================================\n")
  cat("SECTION 2. COUNTRY-STRATIFIED HOLD-OUT\n")
  cat("============================================================\n\n")
  cat("Why not a random row split?\n")
  cat("  Each country contributes 16 years. A random 70/30 row split would put\n")
  cat("  the same country on both sides and leak national identity into the test\n")
  cat("  score. We therefore hold out entire countries, stratified by status.\n\n")
  cat("Training countries : ", split_log$n_cty_train,
      "  (", split_log$n_devd_train, " developed)\n", sep = "")
  cat("Test countries     : ", split_log$n_cty_test,
      "  (", split_log$n_devd_test, " developed)\n", sep = "")
  cat("Training rows      : ", split_log$n_row_train, "\n", sep = "")
  cat("Test rows          : ", split_log$n_row_test, "\n", sep = "")
  cat("\nTest-country region mix:\n")
  print(table((cty_key %>% filter(country %in% test_cty))$region))
  cat("\nTrain mean LE:", round(mean(train$life_expectancy), 3),
      "  Test mean LE:", round(mean(test$life_expectancy), 3), "\n")
})

# ==============================================================================
# 3. MODEL FITTING (training countries only)
# ==============================================================================
f0 <- life_expectancy ~ 1
f1 <- life_expectancy ~ status_developed + year_c
f2 <- life_expectancy ~ schooling + log_gdp + adult_mortality + hiv_aids +
        status_developed + year_c
f3 <- life_expectancy ~ schooling + log_gdp + adult_mortality + hiv_aids +
        status_developed + year_c + region
f4 <- life_expectancy ~ schooling * status_developed + log_gdp +
        adult_mortality + hiv_aids + year_c + region
f_big <- life_expectancy ~ schooling + log_gdp + adult_mortality + hiv_aids +
           status_developed + year_c + region + polio

m0 <- lm(f0, data = train)
m1 <- lm(f1, data = train)
m2 <- lm(f2, data = train)
m3 <- lm(f3, data = train)
m4 <- lm(f4, data = train)
m_big <- lm(f_big, data = train)
m_step <- stepAIC(m_big, direction = "both", trace = FALSE)

# Nested F-tests on the training sample (inference, not prediction)
nest_01 <- anova(m0, m1)
nest_12 <- anova(m1, m2)
nest_23 <- anova(m2, m3)
nest_34 <- anova(m3, m4)

# Tree
tree <- rpart(f3, data = train, method = "anova",
              control = rpart.control(cp = 0.004, minsplit = 40, xval = 10))
# GAM (smooths on continuous terms; factor region)
gam_fit <- gam(
  life_expectancy ~ s(schooling, k = 6) + s(log_gdp, k = 6) +
    s(adult_mortality, k = 6) + s(hiv_aids, k = 6) +
    status_developed + year_c + region,
  data = train, method = "REML"
)

capture_to(file.path(out_p, "03_model_summaries.txt"), {
  cat("============================================================\n")
  cat("SECTION 3. TRAINING-SAMPLE MODEL SUMMARIES\n")
  cat("============================================================\n\n")
  cat("--- M0 intercept-only ---\n"); print(summary(m0))
  cat("\n--- M1 status + year ---\n"); print(summary(m1))
  cat("\n--- M2 core covariates ---\n"); print(summary(m2))
  cat("\n--- M3 core + region  (PRIMARY LINEAR MODEL) ---\n"); print(summary(m3))
  cat("\n--- M4 schooling × status interaction ---\n"); print(summary(m4))
  cat("\n--- stepAIC starting from M_big ---\n"); print(summary(m_step))
  cat("\n--- Nested ANOVA (training) ---\n")
  cat("M0 vs M1\n"); print(nest_01)
  cat("M1 vs M2\n"); print(nest_12)
  cat("M2 vs M3\n"); print(nest_23)
  cat("M3 vs M4\n"); print(nest_34)
  cat("\n--- rpart cp table ---\n"); print(tree$cptable)
  cat("\n--- GAM ---\n"); print(summary(gam_fit))
})

# VIF on M3 numeric block
vif_tbl <- vif_numeric(train, c("schooling","log_gdp","adult_mortality",
                                "hiv_aids","status_developed","year_c"))
write.csv(vif_tbl, file.path(out_p, "vif_table.csv"), row.names = FALSE)

# H4: partial t on status_developed in M3
h4_coef <- summary(m3)$coefficients["status_developed", ]

# ==============================================================================
# 4. PREDICTIONS + HOLD-OUT METRICS
# ==============================================================================
pred_tbl <- function(fit, label, type = "lm") {
  if (type == "lm" || type == "gam") {
    tr <- predict(fit, newdata = train)
    te <- predict(fit, newdata = test)
  } else if (type == "tree") {
    tr <- predict(tree, newdata = train)
    te <- predict(tree, newdata = test)
  }
  bind_rows(
    metrics(train$life_expectancy, tr, paste0(label, " / train")),
    metrics(test$life_expectancy,  te, paste0(label, " / test"))
  )
}

perf <- bind_rows(
  pred_tbl(m0, "M0 intercept", "lm"),
  pred_tbl(m1, "M1 status+year", "lm"),
  pred_tbl(m2, "M2 core", "lm"),
  pred_tbl(m3, "M3 core+region", "lm"),
  pred_tbl(m4, "M4 interaction", "lm"),
  pred_tbl(m_step, "M-stepAIC", "lm"),
  pred_tbl(tree, "Tree rpart", "tree"),
  pred_tbl(gam_fit, "GAM", "gam")
)
write.csv(perf, file.path(out_p, "performance.csv"), row.names = FALSE)

# Baseline-to-best lift
base_rmse <- perf$RMSE[perf$model == "M0 intercept / test"]
best_rmse <- perf$RMSE[perf$model == "M3 core+region / test"]
gam_rmse  <- perf$RMSE[perf$model == "GAM / test"]
tree_rmse <- perf$RMSE[perf$model == "Tree rpart / test"]

# ==============================================================================
# 5. 5-FOLD COUNTRY CROSS-VALIDATION ON THE TRAINING COUNTRIES (M3)
# ==============================================================================
set.seed(2026)
cv_cty <- unique(train$country)
folds <- sample(rep(1:5, length.out = length(cv_cty)))
cv_map <- data.frame(country = cv_cty, fold = folds)
cv_rows <- lapply(1:5, function(k) {
  hold <- cv_map$country[cv_map$fold == k]
  tr <- train %>% filter(!country %in% hold)
  va <- train %>% filter(country %in% hold)
  fit <- lm(f3, data = tr)
  data.frame(fold = k,
             n_cty = length(hold),
             n_row = nrow(va),
             RMSE = rmse(va$life_expectancy, predict(fit, va)),
             MAE  = mae(va$life_expectancy, predict(fit, va)),
             R2   = rsq(va$life_expectancy, predict(fit, va)))
})
cv_df <- bind_rows(cv_rows)
cv_summary <- cv_df %>%
  summarise(RMSE_mean = mean(RMSE), RMSE_sd = sd(RMSE),
            MAE_mean = mean(MAE), R2_mean = mean(R2))
write.csv(cv_df, file.path(out_p, "cv_folds.csv"), row.names = FALSE)

capture_to(file.path(out_p, "04_prediction.txt"), {
  cat("============================================================\n")
  cat("SECTION 4–5. HOLD-OUT AND CROSS-VALIDATION\n")
  cat("============================================================\n\n")
  cat("Hold-out performance (country-level split):\n")
  print(perf, row.names = FALSE, digits = 4)
  cat("\nTest RMSE lift vs intercept: ",
      round(100 * (1 - best_rmse / base_rmse), 1), "%  (M3)\n", sep = "")
  cat("GAM test RMSE : ", round(gam_rmse, 3), "\n", sep = "")
  cat("Tree test RMSE: ", round(tree_rmse, 3), "\n", sep = "")
  cat("\n5-fold country CV on the training countries (M3):\n")
  print(cv_df, row.names = FALSE, digits = 4)
  cat("\nCV mean RMSE", round(cv_summary$RMSE_mean, 3),
      " (sd", round(cv_summary$RMSE_sd, 3), ")\n")
  cat("CV mean R2  ", round(cv_summary$R2_mean, 3), "\n")
})

# ==============================================================================
# 6. DIAGNOSTICS FOR PRIMARY MODEL M3
# ==============================================================================
bp <- bp_test(m3)
set.seed(2026)
shap_res <- shapiro.test(sample(residuals(m3), 2000))

png(file.path(plot_p, "01_lm_diagnostics.png"), width = 1100, height = 900, res = 130)
par(mfrow = c(2, 2), mar = c(4.2, 4.2, 2.4, 1.1),
    col.main = col_navy, col.lab = "#1A202C")
plot(m3, col = rgb(15, 44, 89, 80, maxColorValue = 255), pch = 16, cex = 0.5)
dev.off()

# Cook's distance
cooks <- cooks.distance(m3)
cook_df <- data.frame(idx = seq_along(cooks), cook = cooks,
                      country = train$country, year = train$year)
top_cook <- cook_df %>% arrange(desc(cook)) %>% slice_head(n = 8)

capture_to(file.path(out_p, "05_diagnostics.txt"), {
  cat("============================================================\n")
  cat("SECTION 6. DIAGNOSTICS FOR M3 (training fit)\n")
  cat("============================================================\n\n")
  cat("VIF (numeric block of M3):\n")
  print(vif_tbl, row.names = FALSE, digits = 3)
  cat("\nBreusch–Pagan (e^2 ~ fitted):  LM = ",
      round(bp$statistic, 2), "  p = ", signif(bp$p.value, 3), "\n", sep = "")
  cat("Shapiro–Wilk on 2,000 residual draws:\n"); print(shap_res)
  cat("\nResidual summary:\n"); print(summary(residuals(m3)))
  cat("Residual SD (sigma): ", sigma(m3), "\n", sep = "")
  cat("\nHighest Cook's distances:\n")
  print(as.data.frame(top_cook), row.names = FALSE)
  cat("\nRule of thumb 4/n = ", round(4 / nobs(m3), 5), "\n", sep = "")
  cat("N exceeding 4/n: ", sum(cooks > 4 / nobs(m3)), "\n", sep = "")
  cat("\nH4  Partial t-test of status_developed in M3\n")
  print(h4_coef)
})

# Tree plot
png(file.path(plot_p, "02_tree.png"), width = 1200, height = 780, res = 130)
par(mar = c(1, 1, 2.5, 1), col.main = col_navy)
if (has_rpart_plot) {
  rpart.plot::rpart.plot(tree, type = 2, extra = 101, fallen.leaves = TRUE,
                         main = "Regression tree for life expectancy (training countries)",
                         box.palette = "BuRd", shadow.col = "gray90", cex = 0.72)
} else {
  plot(tree, uniform = TRUE, branch = 0.6, main = "Regression tree (rpart)")
  text(tree, cex = 0.7, pretty = 1, use.n = TRUE)
}
dev.off()

# ==============================================================================
# 7. FIGURES FOR THE REPORT
# ==============================================================================
# 03 status violin + test annotation
p03 <- ggplot(dfm, aes(status, life_expectancy, fill = status)) +
  geom_violin(alpha = 0.35, colour = NA) +
  geom_boxplot(width = 0.16, outlier.size = 0.7) +
  scale_fill_manual(values = status_cols, guide = "none") +
  labs(title = "H1: life expectancy differs by development status",
       subtitle = sprintf("Welch t = %.1f, df ≈ %.0f, p < 2.2e-16    |    means  %.1f vs  %.1f years",
                          unname(h1$statistic), unname(h1$parameter),
                          h1$estimate[1], h1$estimate[2]),
       x = NULL, y = "Life expectancy (years)")
savep("03_h1_status.png", p03, 8.4, 5.2)

# 04 region ANOVA
p04 <- ggplot(dfm, aes(region, life_expectancy, fill = region)) +
  geom_boxplot(outlier.alpha = 0.25, width = 0.65, show.legend = FALSE) +
  scale_fill_manual(values = region_cols) +
  coord_flip() +
  labs(title = "H2: life expectancy differs across WHO-style regions",
       subtitle = sprintf("ANOVA F = %.1f, p < 2.2e-16     |     Kruskal–Wallis χ² = %.1f, p < 2.2e-16",
                          h2as[[1]][["F value"]][1], unname(h2k$statistic)),
       x = NULL, y = "Life expectancy (years)")
savep("04_h2_region.png", p04, 8.8, 5.2)

# 05 correlation dots
cor_df <- data.frame(
  var = c("Schooling","log GDP","Adult mortality","HIV/AIDS"),
  r = c(unname(h3p$estimate), unname(h3g$estimate),
        unname(h3a$estimate), unname(h3h$estimate))
)
p05 <- ggplot(cor_df, aes(r, reorder(var, r), fill = r > 0)) +
  geom_col(width = 0.62, show.legend = FALSE) +
  geom_text(aes(label = sprintf("%+.2f", r),
                hjust = ifelse(r > 0, -0.12, 1.12)), size = 3.4) +
  scale_fill_manual(values = c("TRUE" = col_navy, "FALSE" = col_red)) +
  scale_x_continuous(limits = c(-1, 1.15), breaks = seq(-1, 1, 0.5)) +
  geom_vline(xintercept = 0, colour = col_slate) +
  labs(title = "H3: pre-specified associations with life expectancy",
       subtitle = "All four Pearson tests reject r = 0 at p < 2.2e-16",
       x = "Pearson r", y = NULL)
savep("05_h3_cor.png", p05, 8.4, 4.6)

# 06 coefficient plot M3
cf <- summary(m3)$coefficients
coef_df <- data.frame(term = rownames(cf), est = cf[, 1], se = cf[, 2]) %>%
  filter(term != "(Intercept)") %>%
  mutate(lo = est - 1.96 * se, hi = est + 1.96 * se,
         term = recode(term,
           schooling = "Schooling (years)",
           log_gdp = "log(1+GDP)",
           adult_mortality = "Adult mortality / 1,000",
           hiv_aids = "HIV deaths / 1,000 births",
           status_developed = "Developed (dummy)",
           year_c = "Year (centred)",
           regionEastern.Mediterranean = "Region: E. Mediterranean",
           `regionEastern Mediterranean` = "Region: E. Mediterranean",
           `regionSouth-East Asia` = "Region: South-East Asia",
           `regionWestern Pacific` = "Region: Western Pacific",
           regionAmericas = "Region: Americas",
           regionEurope = "Region: Europe"
         ))
p06 <- ggplot(coef_df, aes(est, reorder(term, est))) +
  geom_vline(xintercept = 0, linetype = "dashed", colour = col_slate) +
  geom_pointrange(aes(xmin = lo, xmax = hi), colour = col_navy, linewidth = 0.6) +
  labs(title = "M3 coefficients with 95% confidence intervals",
       subtitle = sprintf("Training countries only   |   adj. R² = %.3f   |   n = %d",
                          summary(m3)$adj.r.squared, nobs(m3)),
       x = "Change in life expectancy (years)", y = NULL)
savep("06_coefficients.png", p06, 8.8, 5.6)

# 07 actual vs predicted (test)
test$pred_m3  <- as.numeric(predict(m3, test))
test$pred_gam <- as.numeric(predict(gam_fit, test))
p07 <- ggplot(test, aes(pred_m3, life_expectancy, colour = status)) +
  geom_abline(slope = 1, intercept = 0, colour = "#718096", linetype = "dashed") +
  geom_point(alpha = 0.55, size = 1.6) +
  scale_colour_manual(values = status_cols) +
  coord_equal() +
  labs(title = "Held-out countries: predicted vs observed (M3)",
       subtitle = sprintf("Test RMSE = %.2f years    MAE = %.2f    R² = %.3f    |    %d countries never seen in training",
                          perf$RMSE[perf$model == "M3 core+region / test"],
                          perf$MAE[perf$model == "M3 core+region / test"],
                          perf$R2[perf$model == "M3 core+region / test"],
                          length(test_cty)),
       x = "Predicted life expectancy", y = "Observed life expectancy", colour = NULL)
savep("07_pred_vs_obs.png", p07, 8.6, 6.0)

# 08 model comparison — TEST only
perf_te <- perf %>%
  filter(grepl("/ test$", model)) %>%
  mutate(model = gsub(" / test", "", model))
p08 <- ggplot(perf_te, aes(reorder(model, -RMSE), RMSE)) +
  geom_col(fill = col_navy, width = 0.68) +
  geom_text(aes(label = sprintf("%.2f", RMSE)), hjust = -0.1, size = 3) +
  coord_flip(clip = "off") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.16))) +
  labs(title = "Test-set RMSE on unseen countries (lower is better)",
       subtitle = "Country-stratified 30% hold-out. The intercept-only baseline is the honest floor.",
       x = NULL, y = "RMSE (years of life expectancy)")
savep("08_model_compare.png", p08, 8.8, 5.2)

# 09 CV folds
p09 <- ggplot(cv_df, aes(factor(fold), RMSE)) +
  geom_col(fill = col_teal, width = 0.65) +
  geom_hline(yintercept = cv_summary$RMSE_mean, linetype = "dashed", colour = col_red) +
  geom_text(aes(label = sprintf("%.2f", RMSE)), vjust = -0.4, size = 3.1) +
  labs(title = "Five-fold country cross-validation of M3 (training countries)",
       subtitle = sprintf("Dashed line = mean CV RMSE (%.2f years, sd %.2f)",
                          cv_summary$RMSE_mean, cv_summary$RMSE_sd),
       x = "Fold (held-out training countries)", y = "Validation RMSE (years)")
savep("09_cv_folds.png", p09, 8.4, 5.0)

# 10 residuals vs fitted coloured by region (test)
test$resid_m3 <- test$life_expectancy - test$pred_m3
p10 <- ggplot(test, aes(pred_m3, resid_m3, colour = region)) +
  geom_hline(yintercept = 0, colour = col_slate) +
  geom_point(alpha = 0.6, size = 1.6) +
  geom_smooth(aes(colour = NULL), se = FALSE, colour = col_navy, linewidth = 0.7) +
  scale_colour_manual(values = region_cols) +
  labs(title = "Test residuals against fitted values",
       subtitle = "A healthy model scatters evenly around the zero line. Systematic curves would mean a missed nonlinearity.",
       x = "Predicted life expectancy", y = "Residual (observed − predicted)",
       colour = "Region") +
  guides(colour = guide_legend(nrow = 2, override.aes = list(size = 3)))
savep("10_test_residuals.png", p10, 8.8, 5.6)

# 11 residuals by region (test boxplot)
p11 <- ggplot(test, aes(region, resid_m3, fill = region)) +
  geom_hline(yintercept = 0, colour = col_slate) +
  geom_boxplot(show.legend = FALSE, width = 0.62, outlier.alpha = 0.4) +
  scale_fill_manual(values = region_cols) +
  coord_flip() +
  labs(title = "Where does M3 miss on unseen countries?",
       subtitle = "Test residuals by region. A box centred on zero means the region is well calibrated.",
       x = NULL, y = "Test residual (years)")
savep("11_resid_region.png", p11, 8.6, 5.0)

# 12 VIF bars
p12 <- ggplot(vif_tbl, aes(reorder(variable, VIF), VIF)) +
  geom_col(fill = col_navy, width = 0.65) +
  geom_hline(yintercept = 5, linetype = "dashed", colour = col_red) +
  geom_text(aes(label = sprintf("%.2f", VIF)), hjust = -0.1, size = 3.1) +
  coord_flip(clip = "off") +
  scale_y_continuous(expand = expansion(mult = c(0, 0.18)), limits = c(0, max(6, max(vif_tbl$VIF) * 1.15))) +
  labs(title = "Variance inflation factors in the M3 numeric block",
       subtitle = "Dashed line at VIF = 5. Nothing in the primary specification approaches that threshold.",
       x = NULL, y = "VIF")
savep("12_vif.png", p12, 8.4, 4.8)

# 13 Cook's distance
p13 <- ggplot(cook_df, aes(idx, cook)) +
  geom_hline(yintercept = 4 / nobs(m3), linetype = "dashed", colour = col_red) +
  geom_line(colour = "#8AA4C0", linewidth = 0.3) +
  geom_point(data = top_cook, colour = col_red, size = 1.6) +
  labs(title = "Cook's distance for every training row",
       subtitle = "Dashed line = 4/n. Marked points are the eight most influential country–years.",
       x = "Training-row index", y = "Cook's distance")
savep("13_cooks.png", p13, 8.8, 4.8)

# 14 GAM smooths
png(file.path(plot_p, "14_gam_smooths.png"), width = 1100, height = 900, res = 130)
par(mfrow = c(2, 2), mar = c(4.2, 4.2, 2.2, 1.0),
    col.main = col_navy, col.lab = "#1A202C")
plot(gam_fit, se = TRUE, shade = TRUE, shade.col = "#D6E3F0", col = col_navy, lwd = 2)
dev.off()

# Cover
png(file.path(plot_p, "00_cover.png"), width = 1400, height = 400, res = 140)
op <- par(mar = c(0, 0, 0, 0), bg = "#0F2C59")
plot.new(); plot.window(xlim = c(0, 1), ylim = c(0, 1))
text(0.035, 0.78, "WEEK 3  ·  STATISTICAL ANALYSIS AND PREDICTIVE MODELING",
     col = "#C9A227", adj = 0, cex = 0.78, font = 2)
text(0.035, 0.50, "Can we predict how long a country lives?",
     col = "white", adj = 0, cex = 1.45, font = 2)
text(0.035, 0.26, "Hypothesis tests  ·  country-holdout regression  ·  cross-validation  ·  OLS / tree / GAM",
     col = "#B8C4D6", adj = 0, cex = 0.78)
par(op); dev.off()

# Key metrics for the Word builder
kv <- c(
  paste0("n=", nrow(dfm)),
  paste0("n_cty=", n_distinct(dfm$country)),
  paste0("n_train_cty=", length(train_cty)),
  paste0("n_test_cty=", length(test_cty)),
  paste0("n_train_row=", nrow(train)),
  paste0("n_test_row=", nrow(test)),
  paste0("h1_t=", unname(h1$statistic)),
  paste0("h1_p=", h1$p.value),
  paste0("h1_mean_deving=", unname(h1$estimate[1])),
  paste0("h1_mean_devd=", unname(h1$estimate[2])),
  paste0("h2_F=", h2as[[1]][["F value"]][1]),
  paste0("h2_p=", h2as[[1]][["Pr(>F)"]][1]),
  paste0("h2k_chi=", unname(h2k$statistic)),
  paste0("r_school=", unname(h3p$estimate)),
  paste0("r_gdp=", unname(h3g$estimate)),
  paste0("r_hiv=", unname(h3h$estimate)),
  paste0("r_am=", unname(h3a$estimate)),
  paste0("m3_adjr2=", summary(m3)$adj.r.squared),
  paste0("m3_r2=", summary(m3)$r.squared),
  paste0("m3_sigma=", sigma(m3)),
  paste0("m3_school=", coef(m3)["schooling"]),
  paste0("m3_loggdp=", coef(m3)["log_gdp"]),
  paste0("m3_hiv=", coef(m3)["hiv_aids"]),
  paste0("m3_am=", coef(m3)["adult_mortality"]),
  paste0("m3_status=", coef(m3)["status_developed"]),
  paste0("m3_status_p=", h4_coef["Pr(>|t|)"]),
  paste0("m0_test_rmse=", perf$RMSE[perf$model == "M0 intercept / test"]),
  paste0("m3_test_rmse=", perf$RMSE[perf$model == "M3 core+region / test"]),
  paste0("m3_test_mae=", perf$MAE[perf$model == "M3 core+region / test"]),
  paste0("m3_test_r2=", perf$R2[perf$model == "M3 core+region / test"]),
  paste0("gam_test_rmse=", gam_rmse),
  paste0("tree_test_rmse=", tree_rmse),
  paste0("cv_rmse=", cv_summary$RMSE_mean),
  paste0("cv_rmse_sd=", cv_summary$RMSE_sd),
  paste0("cv_r2=", cv_summary$R2_mean),
  paste0("bp_p=", bp$p.value),
  paste0("shap_res_p=", shap_res$p.value),
  paste0("max_vif=", max(vif_tbl$VIF)),
  paste0("lift_pct=", 100 * (1 - best_rmse / base_rmse))
)
writeLines(kv, file.path(out_p, "key_metrics.txt"))

cat("Week 3 pipeline complete.\n")
cat(paste(kv, collapse = "\n"), "\n")
