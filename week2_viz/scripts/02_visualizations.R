################################################################################
# Week 2 — Data Visualization and Insight Communication
# Dataset : cleaned WHO Life Expectancy panel (from Week 1)
# Focus   : narrative graphics with ggplot2 + lattice
################################################################################

suppressPackageStartupMessages({
  library(dplyr)
  library(tidyr)
  library(ggplot2)
  library(scales)
  library(gridExtra)
  library(grid)
  library(lattice)
  library(RColorBrewer)
})

.args <- commandArgs(trailingOnly = FALSE)
.file <- sub("^--file=", "", grep("^--file=", .args, value = TRUE))
if (length(.file) && nzchar(.file[[1]])) {
  week_dir <- normalizePath(file.path(dirname(.file[[1]]), ".."), winslash = "/", mustWork = TRUE)
} else if (file.exists("scripts/02_visualizations.R")) {
  week_dir <- normalizePath(".", winslash = "/", mustWork = TRUE)
} else if (file.exists("week2_viz/scripts/02_visualizations.R")) {
  week_dir <- normalizePath("week2_viz", winslash = "/", mustWork = TRUE)
} else {
  stop("Cannot locate week2_viz. Run from the repo root or week2_viz/.")
}
repo_dir <- normalizePath(file.path(week_dir, ".."), winslash = "/", mustWork = TRUE)
plot_p   <- file.path(week_dir, "plots")
out_p    <- file.path(week_dir, "outputs")
dir.create(plot_p, showWarnings = FALSE, recursive = TRUE)
dir.create(out_p,  showWarnings = FALSE, recursive = TRUE)

df <- read.csv(file.path(repo_dir, "data", "processed", "life_expectancy_cleaned.csv"),
               stringsAsFactors = FALSE)
df$country <- gsub("C<U\\+00F4>te d'Ivoire", "Côte d'Ivoire", df$country)
df$country <- gsub("Cote d'Ivoire", "Côte d'Ivoire", df$country)
df$status <- factor(df$status, levels = c("Developing", "Developed"))

# ------------------------------------------------------------------------------
# WHO-style regions (manual mapping of the 183 analysis countries)
# ------------------------------------------------------------------------------
africa <- c(
  "Algeria","Angola","Benin","Botswana","Burkina Faso","Burundi","Cabo Verde",
  "Cameroon","Central African Republic","Chad","Comoros","Congo",
  "Cote d'Ivoire","Côte d'Ivoire","Democratic Republic of the Congo",
  "Djibouti","Egypt","Equatorial Guinea","Eritrea","Ethiopia","Gabon","Gambia",
  "Ghana","Guinea","Guinea-Bissau","Kenya","Lesotho","Liberia","Libya",
  "Madagascar","Malawi","Mali","Mauritania","Mauritius","Morocco","Mozambique",
  "Namibia","Niger","Nigeria","Rwanda","Sao Tome and Principe","Senegal",
  "Seychelles","Sierra Leone","Somalia","South Africa","South Sudan","Sudan",
  "Swaziland","Togo","Tunisia","Uganda","United Republic of Tanzania",
  "Zambia","Zimbabwe"
)
americas <- c(
  "Antigua and Barbuda","Argentina","Bahamas","Barbados","Belize","Bolivia (Plurinational State of)",
  "Brazil","Canada","Chile","Colombia","Costa Rica","Cuba","Dominican Republic",
  "Ecuador","El Salvador","Grenada","Guatemala","Guyana","Haiti","Honduras",
  "Jamaica","Mexico","Nicaragua","Panama","Paraguay","Peru",
  "Saint Lucia","Saint Vincent and the Grenadines","Suriname",
  "Trinidad and Tobago","United States of America","Uruguay",
  "Venezuela (Bolivarian Republic of)"
)
emro <- c(
  "Afghanistan","Bahrain","Iran (Islamic Republic of)","Iraq","Jordan",
  "Kuwait","Lebanon","Oman","Pakistan","Qatar","Saudi Arabia",
  "Syrian Arab Republic","United Arab Emirates","Yemen"
)
europe <- c(
  "Albania","Armenia","Austria","Azerbaijan","Belarus","Belgium",
  "Bosnia and Herzegovina","Bulgaria","Croatia","Cyprus","Czechia","Denmark",
  "Estonia","Finland","France","Georgia","Germany","Greece","Hungary","Iceland",
  "Ireland","Israel","Italy","Kazakhstan","Kyrgyzstan","Latvia","Lithuania",
  "Luxembourg","Malta","Montenegro","Netherlands","Norway","Poland","Portugal",
  "Republic of Moldova","Romania","Russian Federation","Serbia","Slovakia",
  "Slovenia","Spain","Sweden","Switzerland",
  "The former Yugoslav republic of Macedonia","Turkey","Turkmenistan",
  "Tajikistan","Ukraine","United Kingdom of Great Britain and Northern Ireland","Uzbekistan"
)
searo <- c(
  "Bangladesh","Bhutan","India","Indonesia","Maldives","Myanmar","Nepal",
  "Sri Lanka","Thailand","Timor-Leste"
)
wpro <- c(
  "Australia","Brunei Darussalam","Cambodia","China",
  "Democratic People's Republic of Korea","Fiji","Japan","Kiribati",
  "Lao People's Democratic Republic","Malaysia",
  "Micronesia (Federated States of)","Mongolia","New Zealand",
  "Papua New Guinea","Philippines","Republic of Korea","Samoa","Singapore",
  "Solomon Islands","Tonga","Vanuatu","Viet Nam"
)

region_of <- function(x) {
  dplyr::case_when(
    x %in% africa   ~ "Africa",
    x %in% americas ~ "Americas",
    x %in% emro     ~ "Eastern Mediterranean",
    x %in% europe   ~ "Europe",
    x %in% searo    ~ "South-East Asia",
    x %in% wpro     ~ "Western Pacific",
    TRUE            ~ "Unassigned"
  )
}
df$region <- factor(region_of(df$country),
                    levels = c("Africa","Eastern Mediterranean","South-East Asia",
                               "Western Pacific","Americas","Europe"))

stopifnot(all(df$region != "Unassigned") || sum(df$region == "Unassigned") == 0)
if (any(is.na(df$region))) {
  cat("Unmapped countries:\n")
  print(unique(df$country[is.na(df$region)]))
}

# Short display names for crowded charts
short_name <- function(x) {
  dplyr::recode(x,
    "United Kingdom of Great Britain and Northern Ireland" = "United Kingdom",
    "United States of America" = "United States",
    "United Republic of Tanzania" = "Tanzania",
    "Bolivia (Plurinational State of)" = "Bolivia",
    "Venezuela (Bolivarian Republic of)" = "Venezuela",
    "Iran (Islamic Republic of)" = "Iran",
    "Lao People's Democratic Republic" = "Lao PDR",
    "Democratic People's Republic of Korea" = "DPR Korea",
    "Democratic Republic of the Congo" = "DR Congo",
    "The former Yugoslav republic of Macedonia" = "North Macedonia",
    "Republic of Moldova" = "Moldova",
    "Republic of Korea" = "Korea, Rep.",
    "Russian Federation" = "Russia",
    "Syrian Arab Republic" = "Syria",
    "Micronesia (Federated States of)" = "Micronesia",
    "Cote d'Ivoire" = "Côte d'Ivoire",
    .default = x
  )
}
df$country_s <- short_name(df$country)

# Palette
col_devd   <- "#1B4F72"
col_deving <- "#C0392B"
col_gold   <- "#C9A227"
col_navy   <- "#0F2C59"
col_teal   <- "#0E7C7B"
col_slate  <- "#4A5568"
status_cols <- c("Developed" = col_devd, "Developing" = col_deving)
region_cols <- c(
  "Africa" = "#C0392B", "Eastern Mediterranean" = "#D68910",
  "South-East Asia" = "#B9770E", "Western Pacific" = "#1A7A6D",
  "Americas" = "#1B6CA8", "Europe" = "#1B4F72"
)

theme_story <- function(base_size = 11) {
  theme_minimal(base_size = base_size) +
    theme(
      plot.title      = element_text(face = "bold", size = base_size + 2.2,
                                     colour = col_navy, margin = margin(b = 4)),
      plot.subtitle   = element_text(colour = col_slate, size = base_size - 0.4,
                                     margin = margin(b = 8)),
      plot.caption    = element_text(colour = "#718096", size = base_size - 2.2),
      axis.title      = element_text(face = "bold", colour = "#1A202C", size = base_size - 0.5),
      axis.text       = element_text(colour = "#2D3748"),
      legend.title    = element_text(face = "bold", size = base_size - 1),
      legend.position = "bottom",
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "#E8EDF2", linewidth = 0.35),
      plot.background  = element_rect(fill = "white", colour = NA),
      panel.background = element_rect(fill = "white", colour = NA),
      strip.text       = element_text(face = "bold", colour = col_navy),
      strip.background = element_rect(fill = "#E8EEF7", colour = NA),
      plot.margin      = margin(8, 12, 8, 8)
    )
}
theme_set(theme_story())

savep <- function(name, plot, w = 9.2, h = 5.6) {
  ggsave(file.path(plot_p, name), plot, width = w, height = h, dpi = 120, bg = "white")
}

# ==============================================================================
# KEY NUMBERS
# ==============================================================================
le_status <- df %>%
  group_by(status) %>%
  summarise(mean = mean(life_expectancy), .groups = "drop")
gap <- diff(le_status$mean[match(c("Developing","Developed"), le_status$status)])

yearly <- df %>%
  group_by(year, status) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")
glob <- df %>%
  group_by(year) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")

chg <- df %>%
  filter(year %in% c(2000, 2015)) %>%
  select(country, country_s, status, region, year, life_expectancy) %>%
  tidyr::pivot_wider(names_from = year, values_from = life_expectancy,
                     names_prefix = "y") %>%
  mutate(delta = y2015 - y2000)

reg2015 <- df %>%
  filter(year == 2015) %>%
  group_by(region) %>%
  summarise(mean_le = mean(life_expectancy), n = n(), .groups = "drop") %>%
  arrange(mean_le)

metrics <- c(
  paste0("n=", nrow(df)),
  paste0("countries=", n_distinct(df$country)),
  paste0("le_mean=", round(mean(df$life_expectancy), 2)),
  paste0("le_devd=", round(mean(df$life_expectancy[df$status=="Developed"]), 2)),
  paste0("le_deving=", round(mean(df$life_expectancy[df$status=="Developing"]), 2)),
  paste0("gap=", round(gap, 2)),
  paste0("glob_2000=", round(glob$mean_le[glob$year==2000], 2)),
  paste0("glob_2015=", round(glob$mean_le[glob$year==2015], 2)),
  paste0("gain_global=", round(glob$mean_le[glob$year==2015]-glob$mean_le[glob$year==2000], 2)),
  paste0("top_gainer=", chg$country_s[which.max(chg$delta)], " ", round(max(chg$delta), 1)),
  paste0("top_loser=",  chg$country_s[which.min(chg$delta)], " ", round(min(chg$delta), 1)),
  paste0("r_school=", round(cor(df$life_expectancy, df$schooling), 3)),
  paste0("r_hiv=", round(cor(df$life_expectancy, df$hiv_aids), 3)),
  paste0("africa_2015=", round(reg2015$mean_le[reg2015$region=="Africa"], 1)),
  paste0("europe_2015=", round(reg2015$mean_le[reg2015$region=="Europe"], 1))
)
writeLines(metrics, file.path(out_p, "key_metrics.txt"))
write.csv(chg, file.path(out_p, "country_change_2000_2015.csv"), row.names = FALSE)
write.csv(reg2015, file.path(out_p, "region_2015.csv"), row.names = FALSE)
cat(paste(metrics, collapse = "\n"), "\n")
cat("Unmapped:", sum(is.na(df$region)), "\n")

# ==============================================================================
# 01  HERO — the two-world gap as a dumbbell
# ==============================================================================
gap_df <- df %>%
  filter(year %in% c(2000, 2015)) %>%
  group_by(status, year) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop") %>%
  mutate(year = factor(year))

p01 <- ggplot(gap_df, aes(x = mean_le, y = status, colour = year)) +
  geom_line(aes(group = status), colour = "#CBD5E0", linewidth = 2.4) +
  geom_point(size = 6.5) +
  geom_text(aes(label = sprintf("%.1f", mean_le)),
            vjust = -1.15, size = 3.4, fontface = "bold", show.legend = FALSE) +
  scale_colour_manual(values = c("2000" = "#8AA4C0", "2015" = col_navy)) +
  scale_x_continuous(limits = c(60, 84), breaks = seq(60, 84, 4)) +
  labs(title = "A twelve-year gap, slowly closing",
       subtitle = "Mean life expectancy in 2000 (pale) and 2015 (navy), by development status",
       x = "Mean life expectancy at birth (years)", y = NULL, colour = NULL,
       caption = "Each point is the unweighted mean of countries in that group and year.")
savep("01_hero_dumbbell.png", p01, 9.0, 4.8)

# ==============================================================================
# 02  ANNOTATED TREND
# ==============================================================================
trend_long <- bind_rows(
  yearly %>% mutate(series = as.character(status)),
  glob   %>% mutate(series = "World", status = NA)
)
p02 <- ggplot(trend_long, aes(x = year, y = mean_le, colour = series)) +
  geom_line(linewidth = 1.15) +
  geom_point(size = 1.8) +
  scale_colour_manual(values = c("Developed" = col_devd, "Developing" = col_deving,
                                 "World" = col_gold)) +
  scale_x_continuous(breaks = seq(2000, 2015, 3)) +
  annotate("text", x = 2001.1, y = 77.1, label = "Developed",
           colour = col_devd, fontface = "bold", hjust = 0, size = 3.2) +
  annotate("text", x = 2001.1, y = 63.4, label = "Developing",
           colour = col_deving, fontface = "bold", hjust = 0, size = 3.2) +
  annotate("text", x = 2013.4, y = 72.7, label = "World",
           colour = col_gold, fontface = "bold", hjust = 0, size = 3.2) +
  labs(title = "The world gained almost five years in fifteen years",
       subtitle = "Annual mean life expectancy, 2000–2015. The developing-country line is steeper.",
       x = NULL, y = "Mean life expectancy (years)", colour = NULL) +
  theme(legend.position = "none")
savep("02_trend_annotated.png", p02, 9.2, 5.4)

# ==============================================================================
# 03  HISTOGRAM + DENSITY
# ==============================================================================
p03 <- ggplot(df, aes(x = life_expectancy, fill = status, colour = status)) +
  geom_histogram(aes(y = after_stat(density)), bins = 28,
                 position = "identity", alpha = 0.38, colour = "white", linewidth = 0.15) +
  geom_density(linewidth = 0.95, fill = NA) +
  scale_fill_manual(values = status_cols) +
  scale_colour_manual(values = status_cols) +
  labs(title = "Two overlapping worlds, not one bell curve",
       subtitle = "Distribution of country–year life expectancy. Developed countries pile up near 80; developing countries stretch from the 40s to the 80s.",
       x = "Life expectancy at birth (years)", y = "Density", fill = NULL, colour = NULL)
savep("03_histogram.png", p03, 9.2, 5.4)

# ==============================================================================
# 04  SMALL MULTIPLES 2000 vs 2015
# ==============================================================================
p04 <- df %>%
  filter(year %in% c(2000, 2015)) %>%
  mutate(year_f = paste("Year", year)) %>%
  ggplot(aes(x = life_expectancy, fill = status)) +
  geom_density(alpha = 0.45, colour = NA) +
  facet_wrap(~ year_f, ncol = 2) +
  scale_fill_manual(values = status_cols) +
  labs(title = "The developing-country distribution shifted right",
       subtitle = "Same two groups, fifteen years apart. The left tail (high-mortality countries) thinned but did not vanish.",
       x = "Life expectancy (years)", y = "Density", fill = NULL)
savep("04_small_multiples.png", p04, 9.2, 4.9)

# ==============================================================================
# 05  SLOPE CHART — selected countries
# ==============================================================================
focus <- c("Sierra Leone","Rwanda","Zimbabwe","Botswana","Ethiopia","India",
           "China","Brazil","Nigeria","South Africa","Russian Federation",
           "United States of America","Japan","Germany","Afghanistan","Haiti")
slope <- df %>%
  filter(country %in% focus, year %in% c(2000, 2015)) %>%
  mutate(country_s = short_name(country))
p05 <- ggplot(slope, aes(x = factor(year), y = life_expectancy, group = country_s,
                         colour = status)) +
  geom_line(linewidth = 0.85) +
  geom_point(size = 2.2) +
  geom_text(data = slope %>% filter(year == 2000),
            aes(label = country_s), hjust = 1.08, size = 2.7, show.legend = FALSE) +
  geom_text(data = slope %>% filter(year == 2015),
            aes(label = sprintf("%.0f", life_expectancy)), hjust = -0.25, size = 2.5,
            show.legend = FALSE) +
  scale_colour_manual(values = status_cols) +
  scale_x_discrete(expand = expansion(mult = c(0.42, 0.18))) +
  labs(title = "Sixteen countries, two dates: who moved?",
       subtitle = "A slope chart connects each country’s 2000 life expectancy to its 2015 value. Steep upward lines are the big gainers.",
       x = NULL, y = "Life expectancy (years)", colour = NULL)
savep("05_slope.png", p05, 9.0, 7.0)

# ==============================================================================
# 06  GAINERS AND LOSERS
# ==============================================================================
top_bot <- bind_rows(
  chg %>% arrange(desc(delta)) %>% slice_head(n = 10) %>% mutate(grp = "Largest gains, 2000–2015"),
  chg %>% arrange(delta) %>% slice_head(n = 8) %>% mutate(grp = "Smallest gains / losses, 2000–2015")
)
p06 <- ggplot(top_bot, aes(x = reorder(country_s, delta), y = delta, fill = status)) +
  geom_col(width = 0.72) +
  geom_hline(yintercept = 0, colour = "#718096") +
  geom_text(aes(label = sprintf("%+.1f", delta),
                hjust = ifelse(delta >= 0, -0.1, 1.1)), size = 2.7) +
  coord_flip(clip = "off") +
  facet_wrap(~ grp, scales = "free_y", ncol = 1) +
  scale_fill_manual(values = status_cols) +
  scale_y_continuous(expand = expansion(mult = c(0.18, 0.18))) +
  labs(title = "Progress was real — and uneven",
       subtitle = "Change in national life expectancy between 2000 and 2015, in years",
       x = NULL, y = "Years gained (or lost)", fill = NULL)
savep("06_gainers_losers.png", p06, 9.0, 7.2)

# ==============================================================================
# 07  LOLLIPOP RANKINGS 2015
# ==============================================================================
rank15 <- df %>%
  filter(year == 2015) %>%
  transmute(country_s, status, le = life_expectancy)
rank_plot <- bind_rows(
  rank15 %>% arrange(desc(le)) %>% slice_head(n = 12) %>% mutate(grp = "Highest life expectancy, 2015"),
  rank15 %>% arrange(le) %>% slice_head(n = 12) %>% mutate(grp = "Lowest life expectancy, 2015")
)
p07 <- ggplot(rank_plot, aes(x = reorder(country_s, le), y = le, colour = status)) +
  geom_segment(aes(xend = country_s, y = 40, yend = le), linewidth = 0.55) +
  geom_point(size = 2.8) +
  geom_text(aes(label = sprintf("%.0f", le)), hjust = -0.25, size = 2.5, show.legend = FALSE) +
  coord_flip(clip = "off") +
  facet_wrap(~ grp, scales = "free_y") +
  scale_colour_manual(values = status_cols) +
  scale_y_continuous(limits = c(40, 95), expand = expansion(mult = c(0, 0.08))) +
  labs(title = "A 35-year gap between the longest- and shortest-lived countries",
       subtitle = "National life expectancy in 2015. The entire bottom panel is in sub-Saharan Africa.",
       x = NULL, y = "Life expectancy in 2015 (years)", colour = NULL)
savep("07_lollipop.png", p07, 9.4, 6.2)

# ==============================================================================
# 08  HEATMAP — 18 illustrative countries × year
# ==============================================================================
heat_cty <- c("Japan","Germany","Australia","United States of America","China",
              "Brazil","India","Russian Federation","Egypt","Indonesia",
              "Nigeria","Ethiopia","South Africa","Botswana","Rwanda",
              "Afghanistan","Haiti","Sierra Leone")
heat <- df %>%
  filter(country %in% heat_cty) %>%
  mutate(country_s = factor(short_name(country),
                            levels = rev(short_name(heat_cty))))
p08 <- ggplot(heat, aes(x = year, y = country_s, fill = life_expectancy)) +
  geom_tile(colour = "white", linewidth = 0.25) +
  scale_fill_gradientn(
    colours = c("#6B1D1D", "#C0392B", "#F0C27B", "#7FB3D5", "#1B4F72"),
    limits = c(36, 89), name = "Years"
  ) +
  scale_x_continuous(breaks = seq(2000, 2015, 3), expand = c(0, 0)) +
  labs(title = "Eighteen countries, sixteen years: a heat map of longevity",
       subtitle = "Each cell is one country–year. Dark red is shorter life; deep navy is longer life. Watch Botswana and Rwanda change colour.",
       x = NULL, y = NULL)
savep("08_heatmap.png", p08, 9.4, 6.4)

# ==============================================================================
# 09  SCHOOLING BUBBLE
# ==============================================================================
p09 <- df %>%
  filter(year == 2015) %>%
  ggplot(aes(x = schooling, y = life_expectancy, colour = status,
             size = pmax(population, 1e5))) +
  geom_point(alpha = 0.55) +
  geom_smooth(aes(size = NULL), method = "lm", se = FALSE, linewidth = 0.7) +
  scale_colour_manual(values = status_cols) +
  scale_size_area(max_size = 12, guide = "none") +
  labs(title = "More school, longer life — in every country group",
       subtitle = "2015 snapshot. Point size is population. The slope is similar in both groups; developed countries simply sit further up the line.",
       x = "Mean years of schooling", y = "Life expectancy (years)", colour = NULL)
savep("09_schooling.png", p09, 9.2, 5.6)

# ==============================================================================
# 10  PRESTON CURVE
# ==============================================================================
p10 <- df %>%
  filter(year == 2015, gdp > 0) %>%
  ggplot(aes(x = gdp, y = life_expectancy, colour = region)) +
  geom_point(alpha = 0.7, size = 2.1) +
  geom_smooth(aes(colour = NULL), method = "loess", se = TRUE,
              colour = col_navy, linewidth = 0.85, span = 0.7) +
  scale_x_log10(labels = label_number(scale_cut = cut_short_scale())) +
  scale_colour_manual(values = region_cols) +
  labs(title = "Money buys years — then it doesn’t (the Preston curve)",
       subtitle = "2015. Horizontal axis is GDP per capita on a log scale. Extra income adds many years when a country is poor, and almost none when it is rich.",
       x = "GDP per capita (current USD, log scale)", y = "Life expectancy (years)",
       colour = "Region") +
  guides(colour = guide_legend(nrow = 2, override.aes = list(size = 3)))
savep("10_preston.png", p10, 9.2, 5.8)

# ==============================================================================
# 11  HIV
# ==============================================================================
p11 <- df %>%
  filter(year == 2010) %>%
  ggplot(aes(x = hiv_aids, y = life_expectancy, colour = region)) +
  geom_point(alpha = 0.75, size = 2.3) +
  scale_x_continuous(trans = "log1p", breaks = c(0, 0.5, 1, 2, 5, 10, 20, 40)) +
  scale_colour_manual(values = region_cols) +
  labs(title = "Where HIV deaths are high, life expectancy collapses",
       subtitle = "2010, near the peak of the recorded epidemic in this panel. Axis is stretched so both low and extreme HIV burdens are visible.",
       x = "HIV/AIDS deaths per 1,000 live births (log scale)",
       y = "Life expectancy (years)", colour = "Region") +
  guides(colour = guide_legend(nrow = 2, override.aes = list(size = 3)))
savep("11_hiv.png", p11, 9.2, 5.6)

# ==============================================================================
# 12  IMMUNIZATION — grouped bars by region (2015)
# ==============================================================================
imm <- df %>%
  filter(year == 2015) %>%
  group_by(region) %>%
  summarise(Polio = mean(polio), Diphtheria = mean(diphtheria),
            `Hepatitis B` = mean(hepatitis_b), .groups = "drop") %>%
  pivot_longer(-region, names_to = "antigen", values_to = "coverage")
p12 <- ggplot(imm, aes(x = region, y = coverage, fill = antigen)) +
  geom_col(position = position_dodge(width = 0.78), width = 0.72) +
  geom_text(aes(label = sprintf("%.0f", coverage)),
            position = position_dodge(width = 0.78), vjust = -0.35, size = 2.4) +
  scale_fill_manual(values = c("Polio" = col_navy, "Diphtheria" = col_teal,
                               "Hepatitis B" = col_gold)) +
  scale_y_continuous(limits = c(0, 110), breaks = seq(0, 100, 20)) +
  labs(title = "Childhood immunization is high — except where health systems are thinnest",
       subtitle = "Mean coverage in 2015 among one-year-olds, by WHO-style region",
       x = NULL, y = "Mean coverage (%)", fill = NULL) +
  theme(axis.text.x = element_text(angle = 18, hjust = 1))
savep("12_immunization.png", p12, 9.2, 5.6)

# ==============================================================================
# 13  DIVERGING CORRELATIONS
# ==============================================================================
corr_vars <- c("schooling","income_composition","bmi","gdp","diphtheria","polio",
               "alcohol","hepatitis_b","total_expenditure","percentage_expenditure",
               "measles","infant_deaths","under_five_deaths",
               "thinness_1_19","hiv_aids","adult_mortality")
nice <- c(
  schooling = "Years of schooling", income_composition = "Income (HDI index)",
  bmi = "BMI (published)", gdp = "GDP per capita", diphtheria = "Diphtheria coverage",
  polio = "Polio coverage", alcohol = "Alcohol consumption",
  hepatitis_b = "Hepatitis B coverage", total_expenditure = "Gov. health expenditure",
  percentage_expenditure = "Health expenditure / GDP", measles = "Measles cases",
  infant_deaths = "Infant deaths", under_five_deaths = "Under-five deaths",
  thinness_1_19 = "Thinness, ages 1–19", hiv_aids = "HIV/AIDS deaths",
  adult_mortality = "Adult mortality"
)
rvec <- sapply(corr_vars, function(v) cor(df$life_expectancy, df[[v]]))
cdf <- data.frame(var = unname(nice[corr_vars]), r = as.numeric(rvec))
p13 <- ggplot(cdf, aes(x = reorder(var, r), y = r, fill = r > 0)) +
  geom_col(width = 0.72) +
  geom_hline(yintercept = 0, colour = col_slate) +
  geom_text(aes(label = sprintf("%+.2f", r),
                hjust = ifelse(r > 0, -0.12, 1.12)), size = 2.8) +
  coord_flip(clip = "off") +
  scale_fill_manual(values = c("TRUE" = col_devd, "FALSE" = col_deving), guide = "none") +
  scale_y_continuous(limits = c(-1.05, 1.18), breaks = seq(-1, 1, 0.5)) +
  labs(title = "What moves with life expectancy?",
       subtitle = "Pearson correlation with life expectancy across every country–year in the cleaned panel",
       x = NULL, y = "Correlation with life expectancy")
savep("13_correlations.png", p13, 9.0, 6.0)

# ==============================================================================
# 14  REGION BARS 2015
# ==============================================================================
p14 <- df %>%
  filter(year == 2015) %>%
  group_by(region) %>%
  summarise(mean_le = mean(life_expectancy),
            lo = mean(life_expectancy) - 1.96 * sd(life_expectancy)/sqrt(n()),
            hi = mean(life_expectancy) + 1.96 * sd(life_expectancy)/sqrt(n()),
            .groups = "drop") %>%
  ggplot(aes(x = reorder(region, mean_le), y = mean_le, fill = region)) +
  geom_col(width = 0.68, show.legend = FALSE) +
  geom_errorbar(aes(ymin = lo, ymax = hi), width = 0.18, colour = "#2D3748") +
  geom_text(aes(label = sprintf("%.1f", mean_le)), hjust = -0.15, size = 3.2) +
  coord_flip(clip = "off") +
  scale_fill_manual(values = region_cols) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.14)), limits = c(0, 90)) +
  labs(title = "Geography still organises longevity",
       subtitle = "Mean life expectancy in 2015 by WHO-style region, with 95% confidence intervals of the mean",
       x = NULL, y = "Mean life expectancy (years)")
savep("14_region_bars.png", p14, 9.0, 5.2)

# ==============================================================================
# 15  LATTICE box-and-whisker by region (required lattice example)
# ==============================================================================
png(file.path(plot_p, "15_lattice_bwplot.png"), width = 1080, height = 640, res = 120)
print(
  bwplot(life_expectancy ~ region | factor(year, labels = c("2000", "2015")),
         data = df %>% filter(year %in% c(2000, 2015)),
         groups = status,
         xlab = "WHO-style region",
         ylab = "Life expectancy (years)",
         main = list(label = "Lattice: life expectancy by region in the endpoint years",
                     cex = 1.05, col = "#0F2C59", font = 2),
         scales = list(x = list(rot = 28, cex = 0.72), y = list(cex = 0.8)),
         par.settings = list(
           box.rectangle = list(col = "#0F2C59", fill = "#D6E3F0"),
           box.umbrella  = list(col = "#0F2C59"),
           plot.symbol   = list(col = "#C0392B", pch = 16, cex = 0.45),
           strip.background = list(col = "#E8EEF7")
         ),
         layout = c(2, 1))
)
dev.off()

# ==============================================================================
# 16  LATTICE xyplot — schooling vs LE, conditioned on region
# ==============================================================================
png(file.path(plot_p, "16_lattice_xyplot.png"), width = 1100, height = 720, res = 120)
print(
  xyplot(life_expectancy ~ schooling | region,
         data = df %>% filter(year == 2015),
         groups = status,
         auto.key = list(columns = 2, title = "Status", cex.title = 0.85),
         xlab = "Mean years of schooling",
         ylab = "Life expectancy (years)",
         main = list(label = "Lattice: schooling and longevity inside every region (2015)",
                     cex = 1.02, col = "#0F2C59", font = 2),
         col = c("#C0392B", "#1B4F72"), pch = 16, cex = 0.7, alpha = 0.7,
         par.settings = list(strip.background = list(col = "#E8EEF7")),
         panel = function(x, y, ...) {
           panel.grid(h = -1, v = -1, col = "#E8EDF2")
           panel.xyplot(x, y, ...)
           if (length(x) > 4) panel.lmline(x, y, col = "#0F2C59", lwd = 1.4)
         })
)
dev.off()

# ==============================================================================
# 17  CONNECTED TRAJECTORIES in GDP–LE space
# ==============================================================================
traj_cty <- c("China","India","Brazil","Nigeria","South Africa",
              "Russian Federation","Ethiopia","Vietnam" = NA)
# Viet Nam spelling
traj_cty <- c("China","India","Brazil","Nigeria","South Africa",
              "Russian Federation","Ethiopia","Viet Nam")
traj <- df %>%
  filter(country %in% traj_cty) %>%
  mutate(country_s = short_name(country))
p17 <- ggplot(traj, aes(x = gdp, y = life_expectancy, colour = country_s, group = country_s)) +
  geom_path(linewidth = 0.8, arrow = arrow(length = unit(0.14, "cm"), type = "closed")) +
  geom_point(data = traj %>% filter(year %in% c(2000, 2015)), size = 2.1) +
  scale_x_log10(labels = label_number(scale_cut = cut_short_scale())) +
  scale_colour_brewer(palette = "Dark2") +
  labs(title = "Eight national journeys through income and longevity",
       subtitle = "Each path is one country walking from 2000 (no arrow) to 2015 (arrowhead) in the Preston plane.",
       x = "GDP per capita (log scale)", y = "Life expectancy (years)", colour = NULL)
savep("17_trajectories.png", p17, 9.2, 5.8)

# ==============================================================================
# 18  ADULT MORTALITY vs LE, 2015, by region
# ==============================================================================
p18 <- df %>%
  filter(year == 2015) %>%
  ggplot(aes(x = adult_mortality, y = life_expectancy, colour = region)) +
  geom_point(alpha = 0.75, size = 2.2) +
  geom_smooth(aes(colour = NULL), method = "lm", se = FALSE,
              colour = col_navy, linewidth = 0.8) +
  scale_colour_manual(values = region_cols) +
  labs(title = "Working-age death is the other face of short life",
       subtitle = "2015. Adult mortality is the probability of dying between ages 15 and 60, per 1,000 people.",
       x = "Adult mortality (per 1,000)", y = "Life expectancy (years)", colour = "Region") +
  guides(colour = guide_legend(nrow = 2, override.aes = list(size = 3)))
savep("18_adult_mortality.png", p18, 9.2, 5.6)

# ==============================================================================
# Cover banner
# ==============================================================================
png(file.path(plot_p, "00_cover.png"), width = 1400, height = 420, res = 140)
op <- par(mar = c(0, 0, 0, 0), bg = "#0F2C59")
plot.new()
plot.window(xlim = c(2000, 2015), ylim = c(58, 88))
ys_d <- yearly$mean_le[yearly$status == "Developed"]
ys_v <- yearly$mean_le[yearly$status == "Developing"]
ys_w <- glob$mean_le
yrs  <- 2000:2015
polygon(c(yrs, rev(yrs)), c(ys_v, rev(ys_d)), col = "#C9A22733", border = NA)
lines(yrs, ys_d, col = "#8FCBE8", lwd = 3)
lines(yrs, ys_v, col = "#E8A0A0", lwd = 3)
points(yrs, ys_d, col = "#8FCBE8", pch = 16, cex = 0.7)
points(yrs, ys_v, col = "#E8A0A0", pch = 16, cex = 0.7)
text(2000.15, 86.4, "WEEK 2  ·  VISUAL STORYTELLING WITH R", col = "#C9A227",
     adj = 0, cex = 0.78, font = 2)
text(2000.15, 82.6, "How long do people live — and why does it differ?",
     col = "white", adj = 0, cex = 1.45, font = 2)
text(2000.15, 78.7, "WHO Life Expectancy panel  ·  183 countries  ·  2000–2015  ·  ggplot2 + lattice",
     col = "#B8C4D6", adj = 0, cex = 0.78)
text(2000.2, 76.2, "Developed", col = "#8FCBE8", adj = 0, cex = 0.65)
text(2000.2, 62.6, "Developing", col = "#E8A0A0", adj = 0, cex = 0.65)
par(op)
dev.off()

cat("Plots written to", plot_p, "\n")
cat(list.files(plot_p), sep = "\n")
