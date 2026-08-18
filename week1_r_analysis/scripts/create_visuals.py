#!/usr/bin/env python3
"""Create screenshot-style visual aids for the Week 1 report."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "plots"
OUT.mkdir(parents=True, exist_ok=True)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf" if bold
        else "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def mono(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def rstudio_console(filename, title, lines, width=1400, line_h=22):
    """Render an RStudio-like console screenshot."""
    pad_x, pad_top = 22, 78
    n = len(lines)
    height = pad_top + 18 + n * line_h + 28
    img = Image.new("RGB", (width, height), "#F5F5F5")
    d = ImageDraw.Draw(img)

    # Title bar
    d.rectangle([0, 0, width, 36], fill="#E8E8E8")
    d.ellipse([14, 11, 26, 23], fill="#FF5F57")
    d.ellipse([34, 11, 46, 23], fill="#FEBC2E")
    d.ellipse([54, 11, 66, 23], fill="#28C840")
    d.text((88, 8), "RStudio  —  Console  —  01_data_cleaning_eda.R",
           font=font(16, True), fill="#3C3C3C")

    # Tab strip
    d.rectangle([0, 36, width, 68], fill="#F0F0F0")
    d.rectangle([8, 40, 150, 68], fill="#FFFFFF")
    d.line([8, 40, 150, 40], fill="#75AADB", width=3)
    d.text((28, 45), "Console", font=font(14, True), fill="#1A1A1A")
    d.text((170, 45), "Terminal", font=font(14), fill="#777777")
    d.text((270, 45), "Background Jobs", font=font(14), fill="#777777")

    # Console body
    d.rectangle([0, 68, width, height], fill="#FFFFFF")
    y = pad_top
    f = mono(15)
    fb = mono(15, True)
    for raw in lines:
        col = "#1A1A1A"
        use = f
        text = raw
        if raw.startswith("> "):
            col = "#1B4F72"
            use = fb
        elif raw.startswith("#"):
            col = "#6B7280"
        elif "Error" in raw or "NA's" in raw[:8]:
            col = "#9B2C2C"
        elif raw.startswith("[1]") or raw.startswith(" $") or "num " in raw or "int " in raw:
            col = "#1A365D"
        d.text((pad_x, y), text[:130], font=use, fill=col)
        y += line_h

    # Footer status
    d.rectangle([0, height - 22, width, height], fill="#75AADB")
    d.text((12, height - 19), "R 4.5.0  |  x86_64-pc-linux-gnu  |  workspace: week1_r_analysis",
           font=font(12), fill="#FFFFFF")
    img.save(OUT / filename, "PNG")
    print("wrote", filename, img.size)


# --- Screenshot 1: load + str ------------------------------------------------
rstudio_console("ss_01_str.png", "str()", [
    "> raw <- read.csv(\"data/Life_Expectancy_Data.csv\", check.names = FALSE)",
    "> dim(raw)",
    "[1] 2938   22",
    "> names(raw)[c(4, 11, 19)]   # irregular whitespace in headers",
    "[1] \"Life expectancy \"  \" BMI \"  \" thinness  1-19 years\"",
    "> str(raw)",
    "'data.frame':    2938 obs. of  22 variables:",
    " $ Country            : chr  \"Afghanistan\" \"Afghanistan\" \"Afghanistan\" ...",
    " $ Year               : int  2015 2014 2013 2012 2011 2010 2009 ...",
    " $ Status             : chr  \"Developing\" \"Developing\" \"Developing\" ...",
    " $ Life expectancy    : num  65 59.9 59.9 59.5 59.2 58.8 58.6 ...",
    " $ Adult Mortality    : int  263 271 268 272 275 279 281 ...",
    " $ Alcohol            : num  0.01 0.01 0.01 0.01 0.01 0.01 ...",
    " $ Hepatitis B        : int  65 62 64 67 68 66 63 ...",
    " $ GDP                : num  584 613 632 670 63.5 ...",
    " $ Population         : num  3.37e+07 3.28e+05 3.17e+07 3.70e+06 ...",
    " $ Schooling          : num  10.1 10 9.9 9.8 9.5 9.2 8.9 ...",
    "> length(unique(raw$Country)); range(raw$Year); table(raw$Status)",
    "[1] 193",
    "[1] 2000 2015",
    " Developed Developing",
    "       512       2426",
])

# --- Screenshot 2: missingness + summary -------------------------------------
rstudio_console("ss_02_missing.png", "missing", [
    "> colSums(is.na(df))[colSums(is.na(df)) > 0]",
    "         population         hepatitis_b                 gdp",
    "                652                 553                 448",
    "  total_expenditure             alcohol  income_composition",
    "                226                 194                 167",
    "          schooling                 bmi       thinness_1_19",
    "                163                  34                  34",
    "       thinness_5_9               polio          diphtheria",
    "                 34                  19                  19",
    "    life_expectancy     adult_mortality",
    "                 10                  10",
    "> sum(is.na(df)); mean(complete.cases(df))",
    "[1] 2563                    # 3.97% of the full data matrix",
    "[1] 0.5612662               # only 56.1% of rows are complete cases",
    "> summary(df$life_expectancy)",
    "   Min. 1st Qu.  Median    Mean 3rd Qu.    Max.    NA's",
    "  36.30   63.10   72.10   69.22   75.70   89.00      10",
])

# --- Screenshot 3: imputation confirmation -----------------------------------
rstudio_console("ss_03_impute.png", "impute", [
    "> n_before <- nrow(df); df <- df %>% filter(!is.na(life_expectancy))",
    "> cat(n_before, \"->\", nrow(df), \"rows  |  countries:\", n_distinct(df$country))",
    "2938 -> 2928 rows  |  countries: 183",
    "> # within-country linear interpolation, then status-median fallback",
    "> df <- df %>% group_by(country) %>%",
    "+   mutate(across(all_of(impute_cols), ~ interp_one(.x, year))) %>% ungroup()",
    "> sum(is.na(df[impute_cols]))   # remaining after interpolation",
    "[1] 1680                     # countries that never observed the variable",
    "> # status-specific median fill ...",
    "> sum(is.na(df[num_cols]))",
    "[1] 0                        # analysis matrix is now complete",
    "> mean(df$flag_pop_missing); mean(df$flag_hep_missing)",
    "[1] 0.2199454",
    "[1] 0.1888661",
])

# --- Screenshot 4: t-test + OLS ----------------------------------------------
rstudio_console("ss_04_inference.png", "inference", [
    "> t.test(life_expectancy ~ status, data = df)",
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
    "> summary(lm(life_expectancy ~ schooling + log_gdp + adult_mortality +",
    "+                          hiv_aids + bmi + status_developed + year_c, df))",
    "Coefficients:",
    "                 Estimate Std. Error t value Pr(>|t|)",
    "schooling         0.98311    0.03702  26.556  < 2e-16 ***",
    "log_gdp           1.21317    0.07294  16.632  < 2e-16 ***",
    "adult_mortality  -0.02001    0.00084 -23.724  < 2e-16 ***",
    "hiv_aids         -0.50656    0.01859 -27.249  < 2e-16 ***",
    "status_developed  0.96069    0.26040   3.689  0.00023 ***",
    "---",
    "Multiple R-squared:  0.7956    Adjusted R-squared:  0.7951",
])


# --- Cover banner ------------------------------------------------------------
def cover_banner():
    fig, ax = plt.subplots(figsize=(14, 4.6), dpi=160)
    fig.patch.set_facecolor("#0F2C59")
    ax.set_facecolor("#0F2C59")
    years = np.arange(2000, 2016)
    deving = [64.62, 65.01, 65.19, 65.21, 65.37, 66.01, 66.45, 66.86,
              67.41, 67.89, 67.91, 68.52, 68.90, 69.23, 69.50, 69.69]
    devd = [76.80, 77.13, 77.55, 77.94, 78.38, 78.59, 79.13, 79.30,
            78.93, 79.58, 80.15, 80.71, 80.44, 80.68, 81.14, 80.71]
    ax.fill_between(years, deving, devd, color="#C9A227", alpha=0.18)
    ax.plot(years, deving, color="#E8A0A0", lw=2.4)
    ax.plot(years, devd, color="#8FCBE8", lw=2.4)
    ax.scatter(years, deving, color="#E8A0A0", s=18, zorder=3)
    ax.scatter(years, devd, color="#8FCBE8", s=18, zorder=3)
    ax.set_xlim(2000, 2015)
    ax.set_ylim(60, 86)
    ax.axis("off")
    ax.text(2000.1, 84.6, "WHO LIFE EXPECTANCY PANEL", color="#C9A227",
            fontsize=11, fontweight="bold")
    ax.text(2000.1, 80.8, "Data Cleaning & Preliminary Analysis",
            color="white", fontsize=20, fontweight="bold")
    ax.text(2000.1, 77.6, "R 4.5  ·  193 countries  ·  2000–2015  ·  2,938 country-years",
            color="#B8C4D6", fontsize=11)
    ax.text(2000.15, 63.3, "Developing", color="#E8A0A0", fontsize=9)
    ax.text(2000.15, 75.2, "Developed", color="#8FCBE8", fontsize=9)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT / "cover_banner.png", dpi=160, facecolor=fig.get_facecolor())
    plt.close()
    print("wrote cover_banner.png")


# --- Pipeline flowchart ------------------------------------------------------
def pipeline():
    fig, ax = plt.subplots(figsize=(12.2, 7.2), dpi=150)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 7.2)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.set_title("Figure. End-to-end cleaning and analysis pipeline",
                 loc="left", fontsize=13, fontweight="bold", color="#0F2C59", pad=8)

    boxes = [
        (0.3, 5.5, 2.3, 1.2, "#0F2C59", "white", "1. Import\n2,938 × 22 raw CSV\nWHO + UN extract"),
        (3.0, 5.5, 2.3, 1.2, "#1B4F72", "white", "2. Standardise\nsnake_case names\nfactor status"),
        (5.7, 5.5, 2.3, 1.2, "#154360", "white", "3. Audit\nmissingness, dups,\nintegrity, jumps"),
        (8.4, 5.5, 3.4, 1.2, "#6B1D1D", "white", "4. Drop 10 outcome-NA rows\n(micro-states, 1 year each)"),
        (0.3, 3.4, 3.6, 1.4, "#0E7C7B", "white", "5. Impute (panel-aware)\nwithin-country interpolation\n→ status median → flags"),
        (4.3, 3.4, 3.6, 1.4, "#B9770E", "white", "6. Outliers\nIQR + |z|>3 audit\n1/99 winsor + spike repair"),
        (8.3, 3.4, 3.5, 1.4, "#1A5276", "white", "7. Transform & encode\nlog1p, z-score, min-max\ndummy status, year_c"),
        (0.3, 1.15, 3.6, 1.4, "#1B4F72", "white", "8. Univariate EDA\nhistograms, violins,\ndescriptive tables"),
        (4.3, 1.15, 3.6, 1.4, "#1B4F72", "white", "9. Bivariate EDA\ncorrelations, Preston\ncurve, rankings"),
        (8.3, 1.15, 3.5, 1.4, "#0F2C59", "white", "10. Preliminary inference\nWelch t, OLS snapshot\ncleaned CSV export"),
    ]
    for x, y, w, h, fc, tc, txt in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                    facecolor=fc, edgecolor="none", mutation_aspect=0.6))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center",
                color=tc, fontsize=8.4, fontweight="medium")

    arrows = [
        ((2.6, 6.1), (3.0, 6.1)),
        ((5.3, 6.1), (5.7, 6.1)),
        ((8.0, 6.1), (8.4, 6.1)),
        ((10.1, 5.5), (10.1, 4.8)),
        ((10.1, 4.8), (10.05, 4.8)),
        ((2.1, 4.8), (2.1, 4.8)),
    ]
    # top row arrows
    for x in (2.6, 5.3, 8.0):
        ax.annotate("", xy=(x + 0.4, 6.1), xytext=(x, 6.1),
                    arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    # down from step 4 to step 7 then left
    ax.annotate("", xy=(10.05, 4.8), xytext=(10.05, 5.5),
                arrowprops=dict(arrowstyle="-", color="#4A5568", lw=1.4))
    ax.plot([2.1, 10.05], [4.8, 4.8], color="#4A5568", lw=1.4)
    ax.annotate("", xy=(2.1, 4.8), xytext=(2.1, 4.8),
                arrowprops=dict(arrowstyle="-", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(2.1, 4.8), xytext=(10.05, 4.8),
                arrowprops=dict(arrowstyle="-", color="#4A5568", lw=1.4))
    # vertical into mid boxes
    for x in (2.1, 6.1, 10.05):
        ax.annotate("", xy=(x, 4.8), xytext=(x, 4.8),
                    arrowprops=dict(arrowstyle="-", color="#4A5568", lw=1.2))
    ax.annotate("", xy=(2.1, 4.80), xytext=(2.1, 4.80))
    for x, xt in ((2.1, 2.1), (6.1, 6.1), (10.05, 10.05)):
        ax.annotate("", xy=(x, 4.80), xytext=(x, 4.80))
    # mid row downward into bottom
    ax.annotate("", xy=(2.1, 2.55), xytext=(2.1, 3.4),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(6.1, 2.55), xytext=(6.1, 3.4),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(10.05, 2.55), xytext=(10.05, 3.4),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    # mid horizontal
    ax.annotate("", xy=(4.3, 4.1), xytext=(3.9, 4.1),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(8.3, 4.1), xytext=(7.9, 4.1),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(4.3, 1.85), xytext=(3.9, 1.85),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))
    ax.annotate("", xy=(8.3, 1.85), xytext=(7.9, 1.85),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.4))

    ax.text(0.3, 0.35,
            "Principle: every destructive step is justified by a missingness mechanism or a domain rule, never by a default software option.",
            fontsize=8.2, color="#4A5568", style="italic")
    fig.tight_layout()
    fig.savefig(OUT / "pipeline_flowchart.png", dpi=150, facecolor="white")
    plt.close()
    print("wrote pipeline_flowchart.png")


# --- Missing-value decision tree ---------------------------------------------
def decision_tree():
    fig, ax = plt.subplots(figsize=(12.2, 6.8), dpi=150)
    ax.set_xlim(0, 12.2)
    ax.set_ylim(0, 6.8)
    ax.axis("off")
    fig.patch.set_facecolor("white")
    ax.set_title("Figure. Missing-value decision tree applied to each numeric field",
                 loc="left", fontsize=13, fontweight="bold", color="#0F2C59", pad=6)

    def box(x, y, w, h, fc, txt, tc="white", fs=8.2):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.03,rounding_size=0.1",
                                    facecolor=fc, edgecolor="none"))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center",
                color=tc, fontsize=fs)

    box(4.1, 5.7, 4.0, 0.85, "#0F2C59", "Is the field the analysis\noutcome (life_expectancy)?")
    box(0.3, 4.15, 3.4, 0.85, "#6B1D1D", "YES — drop the 10 rows\n(no outcome to analyse)")
    box(8.4, 4.15, 3.5, 0.85, "#1B4F72", "NO — does the country have\n≥ 2 observed years?")
    box(4.6, 2.55, 3.4, 0.85, "#0E7C7B", "YES — linear interpolate\nwithin country (rule = 2)")
    box(8.6, 2.55, 3.3, 0.85, "#B9770E", "NO — never observed.\nUse status-group median")
    box(4.1, 0.85, 4.0, 0.9, "#154360", "Residual NA → global median\nKeep missingness flags for\npopulation, HepB, GDP")

    def arr(x1, y1, x2, y2, lab=None, lx=None, ly=None):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.3))
        if lab:
            ax.text(lx, ly, lab, fontsize=7.5, color="#4A5568", style="italic")

    arr(4.1, 6.1, 2.0, 5.0)
    ax.text(2.15, 5.55, "Yes", fontsize=8, color="#6B1D1D", fontweight="bold")
    arr(8.1, 6.1, 10.15, 5.0)
    ax.text(9.3, 5.55, "No", fontsize=8, color="#1B4F72", fontweight="bold")
    arr(9.4, 4.15, 6.3, 3.4)
    ax.text(7.15, 3.85, "Yes", fontsize=8, color="#0E7C7B", fontweight="bold")
    arr(10.15, 4.15, 10.25, 3.4)
    ax.text(10.4, 3.85, "No", fontsize=8, color="#B9770E", fontweight="bold")
    arr(6.3, 2.55, 6.1, 1.75)
    arr(10.25, 2.55, 7.5, 1.75)

    ax.text(0.3, 0.25,
            "Assumption: missingness is MAR given country identity and development status. Flags let a later model test residual MNAR.",
            fontsize=8, color="#4A5568", style="italic")
    fig.tight_layout()
    fig.savefig(OUT / "missing_decision_tree.png", dpi=150, facecolor="white")
    plt.close()
    print("wrote missing_decision_tree.png")


if __name__ == "__main__":
    cover_banner()
    pipeline()
    decision_tree()
    print("visual aids complete")
