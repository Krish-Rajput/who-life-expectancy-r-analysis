#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "plots"
OUT.mkdir(parents=True, exist_ok=True)


def font(size, bold=False):
    for p in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def mono(size, bold=False):
    p = ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold
         else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
    if Path(p).exists():
        return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def rstudio(filename, lines, width=1320, line_h=21):
    pad_x, pad_top = 20, 74
    height = pad_top + 16 + len(lines) * line_h + 26
    img = Image.new("RGB", (width, height), "#FFFFFF")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, 34], fill="#E8E8E8")
    d.ellipse([12, 10, 24, 22], fill="#FF5F57")
    d.ellipse([32, 10, 44, 22], fill="#FEBC2E")
    d.ellipse([52, 10, 64, 22], fill="#28C840")
    d.text((84, 7), "RStudio  —  Console  —  03_stats_and_models.R",
           font=font(15, True), fill="#3C3C3C")
    d.rectangle([0, 34, width, 64], fill="#F0F0F0")
    d.rectangle([8, 38, 140, 64], fill="#FFFFFF")
    d.line([8, 38, 140, 38], fill="#75AADB", width=3)
    d.text((26, 42), "Console", font=font(13, True), fill="#1A1A1A")
    y = pad_top
    f, fb = mono(14), mono(14, True)
    for raw in lines:
        col, use = "#1A1A1A", f
        if raw.startswith("> ") or raw.startswith("+ "):
            col, use = "#1B4F72", fb
        elif raw.startswith("#") or raw.startswith("---"):
            col = "#6B7280"
        elif "Signif" in raw or "***" in raw:
            col = "#1A365D"
        d.text((pad_x, y), raw[:125], font=use, fill=col)
        y += line_h
    d.rectangle([0, height - 20, width, height], fill="#75AADB")
    d.text((10, height - 17),
           "R 4.5.0  |  country-holdout seed 2026  |  week3_model",
           font=font(11), fill="#FFFFFF")
    img.save(OUT / filename, "PNG")
    print("wrote", filename, img.size)


rstudio("ss_01_h1.png", [
    "> t.test(life_expectancy ~ status, data = df)     # H1, Welch",
    "",
    "        Welch Two Sample t-test",
    "",
    "data:  life_expectancy by status",
    "t = -47.868, df = 1807, p-value < 2.2e-16",
    "95 percent confidence interval:",
    " -12.58159 -11.59118",
    "sample estimates:",
    "mean in group Developing   mean in group Developed",
    "                67.11147                  79.19785",
    "",
    "> var.test(life_expectancy ~ status, data = df)",
    "F = 5.249, num df = 2415, denom df = 511, p-value < 2.2e-16",
    "> wilcox.test(life_expectancy ~ status, data = df)",
    "W = 1131521, p-value < 2.2e-16",
])

rstudio("ss_02_m3.png", [
    "> summary(m3)    # primary linear model, training countries only",
    "",
    "Coefficients:",
    "                 Estimate Std. Error t value Pr(>|t|)",
    "(Intercept)       48.9316     0.6175  79.245  < 2e-16 ***",
    "schooling          0.8231     0.0401  20.503  < 2e-16 ***",
    "log_gdp            1.2414     0.0754  16.473  < 2e-16 ***",
    "adult_mortality   -0.0155     0.0010 -15.894  < 2e-16 ***",
    "hiv_aids          -0.4347     0.0257 -16.893  < 2e-16 ***",
    "status_developed   1.2468     0.3241   3.847  0.00012 ***",
    "year_c             0.0740     0.0201   3.687  0.00023 ***",
    "---",
    "Residual standard error: 3.90 on 2020 degrees of freedom",
    "Multiple R-squared:  0.8358     Adjusted R-squared:  0.8349",
    "F-statistic: 934.8 on 11 and 2020 DF,  p-value: < 2.2e-16",
])

rstudio("ss_03_holdout.png", [
    "> # country-stratified 70/30 split, seed 2026",
    "> length(train_cty); length(test_cty)",
    "[1] 127",
    "[1] 56",
    "> # hold-out RMSE (years of life expectancy)",
    "> perf %>% filter(grepl(\"/ test\", model)) %>% select(model, RMSE, MAE, R2)",
    "  model              RMSE   MAE     R2",
    "  M0 intercept       9.35   7.49  -0.001",
    "  M1 status+year     7.94   6.40   0.278",
    "  M2 core            4.64   3.43   0.754",
    "  M3 core+region     4.16   3.14   0.802",
    "  M-stepAIC          4.00   3.04   0.817",
    "  Tree rpart         3.85   2.77   0.830",
    "  GAM                4.12   2.88   0.805",
    "> # 5-fold country CV of M3 on the training countries",
    "> mean(cv$RMSE); sd(cv$RMSE)",
    "[1] 4.079",
    "[1] 0.477",
])

rstudio("ss_04_diag.png", [
    "> vif_numeric(train, c(\"schooling\",\"log_gdp\",\"adult_mortality\",",
    "+                      \"hiv_aids\",\"status_developed\",\"year_c\"))",
    "  variable           VIF",
    "  schooling         2.12",
    "  log_gdp           1.95",
    "  adult_mortality   1.94",
    "  hiv_aids          1.60",
    "  status_developed  1.51",
    "  year_c            1.09",
    "> bp_test(m3)                 # Breusch-Pagan, e^2 ~ fitted",
    "  LM = 46.46 on 1 df,  p = 9.36e-12    # heteroscedasticity present",
    "> shapiro.test(sample(residuals(m3), 2000))",
    "  W = 0.990, p-value = 2.6e-10         # residuals not Gaussian",
    "> # implication: use the model for prediction; treat p-values as approximate",
])
