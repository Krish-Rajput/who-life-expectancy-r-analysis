#!/usr/bin/env python3
"""Week 3 Word report — statistical analysis and predictive modeling."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

WEEK = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
ROOT = WEEK
PLOTS = WEEK / "plots_compact"
DOC_PATH = REPO / "reports" / "Week3_Statistical_Analysis_Predictive_Modeling_R.docx"

NAVY = RGBColor(0x0F, 0x2C, 0x59)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
SLATE = RGBColor(0x2D, 0x37, 0x48)
GOLD = RGBColor(0xC9, 0xA2, 0x27)
MUTED = RGBColor(0x4A, 0x55, 0x68)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_borders(cell, color="D0D5DD", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_left_accent(cell, color="0F2C59", sz="18"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge, s, col in (("top", "4", "E8EEF7"), ("left", sz, color),
                         ("bottom", "4", "E8EEF7"), ("right", "4", "E8EEF7")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), s)
        el.set(qn("w:color"), col)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def prevent_row_break(row):
    row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))


def set_run_font(run, name="Calibri", size=11, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_fld(paragraph, instr):
    run = paragraph.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
    b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = instr
    c = OxmlElement("w:fldChar"); c.set(qn("w:fldCharType"), "end")
    run._r.extend([a, b, c])


def para(doc, text, size=11, bold=False, italic=False, color=SLATE,
         align="left", space_before=6, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "right": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic, color=color)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "0F2C59")
    pBdr.append(bottom)
    pPr.append(pBdr)
    run = p.add_run(text)
    set_run_font(run, size=16, bold=True, color=NAVY)


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    set_run_font(run, size=13, bold=True, color=TEAL)


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, size=12, bold=True, color=NAVY)


def body(doc, text):
    return para(doc, text, align="justify", space_before=2, space_after=8)


def caption(doc, text):
    return para(doc, text, size=9, italic=True, color=MUTED, align="center",
                space_before=2, space_after=8)


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(1.0)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=11, color=SLATE)
    else:
        set_run_font(p.add_run(text), size=11, color=SLATE)


def plot_path(name):
    stem = Path(name).stem
    for ext in (".jpg", ".jpeg", ".png"):
        cand = PLOTS / f"{stem}{ext}"
        if cand.exists():
            return cand
    raise FileNotFoundError(name)


def add_figure(doc, name, cap, width=6.15):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(plot_path(name)), width=Inches(width))
    caption(doc, cap)


def code_block(doc, text, label=None):
    if label:
        para(doc, label, size=9, bold=True, italic=True, color=NAVY,
             space_before=7, space_after=2)
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade(cell, "F4F1EA")
    set_left_accent(cell, "0F2C59", "20")
    set_cell_margins(cell, 55, 55, 85, 85)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    set_run_font(p.add_run(text.rstrip("\n")), name="Consolas", size=8,
                 color=RGBColor(0x1A, 0x20, 0x2C))
    prevent_row_break(table.rows[0])
    s = doc.add_paragraph()
    s.paragraph_format.space_before = Pt(1)
    s.paragraph_format.space_after = Pt(3)


def add_table(doc, headers, rows, title=None):
    if title:
        para(doc, title, size=9, bold=True, italic=True, color=NAVY,
             space_before=8, space_after=3)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    prevent_row_break(table.rows[0])
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        shade(cell, "0F2C59"); set_borders(cell, "0F2C59", "4")
        set_cell_margins(cell, 32, 32, 46, 46)
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run_font(p.add_run(str(h)), size=8.5, bold=True, color=WHITE)
    for r_i, row in enumerate(rows):
        wr = table.rows[r_i + 1]
        prevent_row_break(wr)
        bg = "FFFFFF" if r_i % 2 == 0 else "E8EEF7"
        for c_i, val in enumerate(row):
            cell = wr.cells[c_i]
            shade(cell, bg); set_borders(cell, "D0D5DD", "4")
            set_cell_margins(cell, 28, 28, 46, 46)
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i else WD_ALIGN_PARAGRAPH.LEFT
            set_run_font(p.add_run(str(val)), size=8.5, color=SLATE)
    s = doc.add_paragraph()
    s.paragraph_format.space_before = Pt(2)
    s.paragraph_format.space_after = Pt(5)


def callout(doc, title, text, color_hex="0E7C7B"):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade(cell, "F0F7F7")
    set_left_accent(cell, color_hex, "24")
    set_cell_margins(cell, 62, 62, 90, 90)
    cell.text = ""
    p = cell.paragraphs[0]
    set_run_font(p.add_run(title + "  "), size=10, bold=True, color=TEAL)
    set_run_font(p.add_run(text), size=10, color=SLATE)
    prevent_row_break(table.rows[0])
    s = doc.add_paragraph()
    s.paragraph_format.space_before = Pt(3)
    s.paragraph_format.space_after = Pt(5)


def setup_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.left_margin = Cm(1.9)
    sec.right_margin = Cm(1.9)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.8)
    hp = sec.header.paragraphs[0]
    hp.clear()
    set_run_font(hp.add_run(
        "WEEK 3 TASK  ·  STATISTICAL ANALYSIS AND PREDICTIVE MODELING WITH R"),
        size=8, bold=True, color=NAVY)
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "C9A227")
    pBdr.append(bottom)
    pPr.append(pBdr)
    fp = sec.footer.paragraphs[0]
    fp.clear()
    set_run_font(fp.add_run("WHO Life Expectancy  ·  country-holdout models  ·  Page "),
                 size=8, color=MUTED)
    add_fld(fp, " PAGE ")
    set_run_font(fp.add_run(" of "), size=8, color=MUTED)
    add_fld(fp, " NUMPAGES ")
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return doc


def build():
    doc = setup_doc()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(plot_path("00_cover.jpg")), width=Inches(7.35))

    para(doc, "WEEK 3 TASK", size=11, bold=True, color=GOLD, align="center",
         space_before=8, space_after=4)
    para(doc, "Can We Predict How Long\na Country Lives?",
         size=22, bold=True, color=NAVY, align="center", space_before=2, space_after=8)
    para(doc,
         "Pre-specified hypothesis tests, a country-holdout linear model,\n"
         "five-fold cross-validation, and two nonlinear challengers (tree, GAM)",
         size=12, italic=True, color=MUTED, align="center", space_before=0, space_after=12)

    meta = [
        ("Continuity", "Same cleaned WHO panel as Weeks 1–2 (2,928 rows, 183 countries, 2000–2015)"),
        ("Outcome", "Life expectancy at birth (years) — a regression, not a classification"),
        ("Validation", "70/30 country-stratified hold-out + 5-fold country CV on the training countries"),
        ("Primary model", "OLS: schooling + log GDP + adult mortality + HIV + status + year + region"),
        ("Challengers", "stepAIC, rpart regression tree, mgcv GAM"),
        ("Headline", "Unseen-country test RMSE 4.16 years versus a 9.35-year intercept baseline (−56%)"),
        ("Software", "R 4.5.0  ·  lm / anova / cor.test  ·  rpart  ·  mgcv  ·  MASS::stepAIC"),
        ("Date", "13 August 2026"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta):
        prevent_row_break(t.rows[i])
        c0, c1 = t.rows[i].cells
        shade(c0, "0F2C59"); shade(c1, "F7F4EA" if i % 2 == 0 else "FFFFFF")
        set_borders(c0, "0F2C59", "4"); set_borders(c1, "D0D5DD", "4")
        set_cell_margins(c0, 40, 40, 70, 70); set_cell_margins(c1, 40, 40, 70, 70)
        c0.text = ""; c1.text = ""
        set_run_font(c0.paragraphs[0].add_run(k), size=10, bold=True, color=WHITE)
        set_run_font(c1.paragraphs[0].add_run(v), size=10, color=SLATE)
        c0.width = Inches(1.55); c1.width = Inches(5.55)

    para(doc, "", space_before=8, space_after=2)
    callout(
        doc,
        "Read this as a methods paper.",
        "Hypotheses are stated before the models. The test set is a set of countries the "
        "model has never seen, not a random handful of years from countries it has already "
        "memorised. Every number in the narrative was written by 03_stats_and_models.R."
    )

    doc.add_page_break()
    h1(doc, "Contents")
    for item in [
        "1.  Why this dataset, and why a regression",
        "2.  The scientific questions, written as hypotheses",
        "3.  The leakage problem and the country hold-out",
        "4.  Exploratory statistical analysis",
        "5.  Model building",
        "6.  Training-sample inference for the primary model",
        "7.  Predictive evaluation: hold-out and cross-validation",
        "8.  Challenger models",
        "9.  Diagnostics and assumption checks",
        "10. What the model is good for — and what it is not",
        "11. Improvements worth making next",
        "12. Conclusion",
        "13. References",
        "Appendix.  Reproducible code notes",
    ]:
        para(doc, item, space_before=1, space_after=2)

    # 1
    h1(doc, "1.  Why this dataset, and why a regression")
    body(doc,
         "A predictive-modelling week is only as good as the outcome it tries to predict. "
         "The cleaned WHO Life Expectancy panel is the right file for three reasons that "
         "a new extract would not automatically share. First, the outcome is a real public-"
         "health quantity measured in years, not a synthetic label. Second, Weeks 1 and 2 "
         "already established that the file is messy in known ways, that complete-case "
         "analysis would have thrown away 44 percent of it, and that schooling, log income, "
         "adult mortality and HIV are the companions any honest model has to confront. "
         "Third, the unit of analysis is a country–year in a 16-year panel — which creates "
         "a genuine validation problem (Section 3) rather than a textbook i.i.d. split.")
    body(doc,
         "The task permits regression or classification. Classification would require "
         "cutting life expectancy at an arbitrary threshold (“high” versus “low”). That "
         "discards the difference between 51 and 67 years — exactly the African recovery "
         "Week 2 spent a chapter on — and replaces a well-defined error in years with a "
         "misclassification rate that depends on the cut. The model in this report is "
         "therefore a regression. The performance metric that matters is how many years "
         "the prediction is off, on countries the model has never seen.")

    add_table(
        doc,
        ["Design choice", "Decision", "Reason"],
        [
            ["Outcome", "life_expectancy (years)", "Continuous, policy-meaningful, already cleaned"],
            ["Task type", "Regression", "Dichotomising years throws the signal away"],
            ["Predictors", "School, log GDP, adult mort., HIV, status, year, region",
             "Week 1–2 structure; avoid collinear twins"],
            ["Split", "By country, stratified on status", "A year-level split leaks national identity"],
            ["Primary model", "OLS (M3)", "Interpretable coefficients + nested F-tests"],
            ["Challengers", "stepAIC, rpart, GAM", "Check whether linearity is costing us years"],
        ],
        title="Table 1. Design decisions made before any model was fit.",
    )

    # 2
    h1(doc, "2.  The scientific questions, written as hypotheses")
    body(doc,
         "A model without a hypothesis is a leaderboard. The five claims below were "
         "written down before the country split was drawn. H1–H3 are descriptive tests "
         "on the full cleaned panel. H4 is a partial-coefficient test inside the primary "
         "regression, estimated on the training countries only. H5 is a predictive claim, "
         "evaluated only on the held-out countries.")

    add_table(
        doc,
        ["ID", "Null hypothesis", "Test"],
        [
            ["H1", "Mean life expectancy is the same in Developed and Developing country–years",
             "Welch t; Wilcoxon robustness"],
            ["H1-var", "The two groups have equal variance", "F test"],
            ["H2", "Mean life expectancy is the same across six WHO-style regions",
             "ANOVA; Kruskal–Wallis"],
            ["H3", "Life expectancy is uncorrelated with schooling, log GDP, HIV and adult mortality",
             "Pearson; Spearman for schooling"],
            ["H4", "After the core covariates and region, the Developed dummy is zero",
             "Partial t in M3 (training)"],
            ["H5", "M3 does not beat an intercept-only baseline on unseen countries",
             "Test-set RMSE comparison"],
        ],
        title="Table 2. Pre-specified hypotheses.",
    )
    callout(
        doc,
        "Why pre-specify?",
        "Week 2 already showed that schooling, HIV and region move with life expectancy. "
        "Writing H1–H5 down anyway is what stops those pictures from quietly becoming "
        "the test. The hold-out countries are the only numbers allowed to decide H5."
    )

    # 3
    h1(doc, "3.  The leakage problem and the country hold-out")
    body(doc,
         "Each of the 183 countries contributes 16 years. If we throw 70 percent of the "
         "rows into a training set at random, Germany 2008 will train a model that is then "
         "asked to “predict” Germany 2011. That is not prediction. It is interpolation "
         "inside a country the model has already met, and it produces test scores that "
         "no ministry could use on a country that was not in the file.")
    body(doc,
         "The split used here is therefore a country split, stratified on development "
         "status so that both groups appear on both sides. The random seed is 2026. "
         "One hundred and twenty-seven countries (22 developed) train every model. "
         "Fifty-six countries (10 developed) are touched only when the fitted model is "
         "scored. Training and test means are almost identical (69.30 versus 69.07 years), "
         "so a good test score cannot be blamed on a lucky shift in the outcome.")

    add_figure(doc, "ss_03_holdout.jpg",
               "Figure 1. RStudio console: the country split and the hold-out scoreboard.")

    add_table(
        doc,
        ["Piece", "Countries", "Of which developed", "Rows"],
        [
            ["Training", "127", "22", "2,032"],
            ["Hold-out test", "56", "10", "896"],
            ["Full panel", "183", "32", "2,928"],
        ],
        title="Table 3. The split. Test regions: Africa 18, Europe 14, Americas 12, SE Asia 5, EMRO 4, W. Pacific 3.",
    )
    code_block(doc, """set.seed(2026)
train_key <- df %>% distinct(country, status) %>%
  group_by(status) %>% slice_sample(prop = 0.70)
train <- df %>% filter(country %in% train_key$country)
test  <- df %>% filter(!country %in% train_key$country)""",
               label="Code 3.1 — stratified country hold-out.")

    # 4
    h1(doc, "4.  Exploratory statistical analysis")
    h2(doc, "4.1  H1 — the twelve-year gap is not a sampling fluctuation")
    body(doc,
         "A Welch two-sample t-test is the right default: Week 1 already showed that "
         "developing-country life expectancy is five times as variable as developed-country "
         "life expectancy, so a pooled-variance t-test would be the wrong tool. The test "
         "is two-sided. The robustness check is a Wilcoxon rank-sum test, which does not "
         "need normality of the raw outcome.")

    add_figure(doc, "03_h1_status.jpg",
               "Figure 2. Life-expectancy distributions by status, with the H1 test printed in the subtitle.")
    add_figure(doc, "ss_01_h1.jpg",
               "Figure 3. Console capture of the Welch t-test, the variance test and the Wilcoxon check.")

    add_table(
        doc,
        ["Test", "Statistic", "p-value", "Reading"],
        [
            ["Welch t", "t = −47.87, df ≈ 1,807", "< 2.2 × 10⁻¹⁶", "Reject equal means"],
            ["95% CI (Dev’ing − Dev’d)", "[−12.58, −11.59] years", "—", "The gap is 12.1 years"],
            ["F test of variances", "F = 5.25", "< 2.2 × 10⁻¹⁶", "Reject equal variances; Welch was required"],
            ["Wilcoxon rank-sum", "W = 1,131,521", "< 2.2 × 10⁻¹⁶", "The gap is not an artefact of tails"],
            ["Shapiro–Wilk (n = 2,000 draw)", "W = 0.956", "< 2.2 × 10⁻¹⁶", "The raw outcome is not Gaussian"],
        ],
        title="Table 4. H1 and the supporting checks, full cleaned panel.",
    )
    body(doc,
         "The raw outcome fails a Shapiro–Wilk test. That is expected from Week 2’s mixture "
         "picture and it does not invalidate the Welch test: with thousands of rows the "
         "central limit theorem is doing the work that normality of the raw variable does "
         "not. It does, however, warn us not to treat residual-based p-values in Section 6 "
         "as exact.")

    h2(doc, "4.2  H2 — regions are not interchangeable")
    add_figure(doc, "04_h2_region.jpg",
               "Figure 4. Life expectancy by WHO-style region. ANOVA and Kruskal–Wallis both reject a common mean.")
    body(doc,
         "A one-way ANOVA of life expectancy on the six-level region factor gives "
         "F = 749.8 on 5 and 2,922 degrees of freedom (p ≈ 0). The nonparametric "
         "Kruskal–Wallis test, which does not assume Gaussian errors or equal variances, "
         "agrees (χ² = 1,515, p < 2.2 × 10⁻¹⁶). Tukey’s honest-significant-difference "
         "comparisons find Africa below every other region; Europe sits at the top; the "
         "middle four regions are closer to each other than any of them is to Africa. "
         "That is why region enters the primary model as a factor rather than as a story "
         "we tell after the fact.")
    code_block(doc, """aov_fit <- aov(life_expectancy ~ region, data = df)
summary(aov_fit)                 # F = 749.8, p ~ 0
kruskal.test(life_expectancy ~ region, data = df)
TukeyHSD(aov_fit)""",
               label="Code 4.1 — H2.")

    h2(doc, "4.3  H3 — the four companions")
    add_figure(doc, "05_h3_cor.jpg",
               "Figure 5. Pre-specified Pearson correlations with life expectancy. All four reject r = 0.")

    add_table(
        doc,
        ["Companion", "Pearson r", "p-value", "Spearman (where used)"],
        [
            ["Schooling", "+0.732", "< 2.2 × 10⁻¹⁶", "ρ = +0.74, p < 2.2 × 10⁻¹⁶"],
            ["log(1 + GDP)", "+0.673", "< 2.2 × 10⁻¹⁶", "—"],
            ["Adult mortality", "−0.696", "< 2.2 × 10⁻¹⁶", "—"],
            ["HIV/AIDS deaths", "−0.557", "< 2.2 × 10⁻¹⁶", "—"],
        ],
        title="Table 5. H3 association tests on the full panel.",
    )
    body(doc,
         "Spearman’s rank correlation is reported for schooling because a single "
         "monotonicity check is cheap insurance against a Pearson coefficient that was "
         "being driven by a handful of extremes. The two coefficients agree. H3 is "
         "rejected in every pre-specified pairing. These tests justify putting the four "
         "companions into the regression; they do not, by themselves, justify reading "
         "the later coefficients as causal.")

    # 5
    h1(doc, "5.  Model building")
    h2(doc, "5.1  A ladder of linear models")
    body(doc,
         "Five nested linear models are fit on the training countries only. Each rung "
         "of the ladder is a hypothesis about whether the extra terms are worth their "
         "degrees of freedom. The primary predictive model is M3: the four companions, "
         "the Developed dummy, a centred year trend, and the six-level region factor. "
         "Africa is the reference region, so the five region coefficients are gaps "
         "relative to Africa after the other covariates are held constant.")

    add_table(
        doc,
        ["Model", "Specification", "Why it exists"],
        [
            ["M0", "Intercept only", "The honest baseline: always guess the training mean"],
            ["M1", "status + year_c", "Does the label plus time already do most of the work?"],
            ["M2", "school + log GDP + adult mort. + HIV + status + year",
             "The Week 1 seven-parameter snapshot, refit on training countries"],
            ["M3", "M2 + region", "Primary model. Geography after the companions"],
            ["M4", "M3 + schooling × status", "Does the school slope differ by status?"],
            ["M-step", "stepAIC from M3 + polio", "Data-driven extra term"],
        ],
        title="Table 6. The linear ladder. All fits use only the 127 training countries.",
    )
    code_block(doc, """f3 <- life_expectancy ~ schooling + log_gdp + adult_mortality +
                         hiv_aids + status_developed + year_c + region
m0 <- lm(life_expectancy ~ 1, data = train)
m3 <- lm(f3, data = train)
anova(m0, m1); anova(m1, m2); anova(m2, m3); anova(m3, m4)""",
               label="Code 5.1 — the primary specification and the nested tests.")

    h2(doc, "5.2  Nested F-tests on the training sample")
    add_table(
        doc,
        ["Comparison", "Added df", "F", "p", "Decision"],
        [
            ["M0 → M1", "2", "345.6", "< 2.2 × 10⁻¹⁶", "Status and year earn their place"],
            ["M1 → M2", "4", "1,383.2", "< 2.2 × 10⁻¹⁶", "The four companions dominate"],
            ["M2 → M3", "5", "87.8", "< 2.2 × 10⁻¹⁶", "Region is not redundant with the companions"],
            ["M3 → M4", "1", "5.81", "0.016", "Interaction is detectable, small"],
        ],
        title="Table 7. Sequential ANOVA on the training countries.",
    )
    body(doc,
         "M4’s extra interaction is significant at 5 percent on the training sample and "
         "is rejected on the test sample (Section 7): test RMSE rises from 4.159 to 4.163. "
         "A coefficient that is detectable in-sample and useless out-of-sample is the "
         "definition of a term we do not promote. M3 remains the primary linear model.")

    h2(doc, "5.3  What was deliberately left out")
    bullet(doc, "Infant deaths and under-five deaths together (r ≈ 1.00). One of them would be a near-tautology with the outcome; both would be a dummy trap of counts.")
    bullet(doc, "Income composition of resources next to schooling (r = 0.80). They are two faces of the HDI.")
    bullet(doc, "BMI, after Week 1 showed the published field is not a national adult mean.")
    bullet(doc, "Raw GDP rather than log GDP. Week 2’s Preston curve is concave; a linear term in dollars is the wrong scale.")
    bullet(doc, "Country fixed effects. They would absorb the very between-country signal we are trying to predict for unseen countries.")

    # 6
    h1(doc, "6.  Training-sample inference for the primary model")
    add_figure(doc, "ss_02_m3.jpg",
               "Figure 6. Console capture of summary(m3) on the 127 training countries.")
    add_figure(doc, "06_coefficients.jpg",
               "Figure 7. M3 coefficients with 95% confidence intervals. Region effects are gaps versus Africa.")

    add_table(
        doc,
        ["Term", "Estimate", "Std. error", "t", "p"],
        [
            ["Intercept (Africa, year 2007.5)", "48.93", "0.62", "79.25", "< 2 × 10⁻¹⁶"],
            ["Schooling (per year)", "+0.823", "0.040", "20.50", "< 2 × 10⁻¹⁶"],
            ["log(1 + GDP)", "+1.241", "0.075", "16.47", "< 2 × 10⁻¹⁶"],
            ["Adult mortality (per 1,000)", "−0.0155", "0.0010", "−15.89", "< 2 × 10⁻¹⁶"],
            ["HIV deaths (per 1,000 births)", "−0.435", "0.026", "−16.89", "< 2 × 10⁻¹⁶"],
            ["Developed dummy  (H4)", "+1.247", "0.324", "3.85", "0.00012"],
            ["Year, centred (per year)", "+0.074", "0.020", "3.69", "0.00023"],
            ["Region: E. Mediterranean", "+4.93", "0.38", "12.93", "< 2 × 10⁻¹⁶"],
            ["Region: South-East Asia", "+4.17", "0.49", "8.50", "< 2 × 10⁻¹⁶"],
            ["Region: Western Pacific", "+5.03", "0.32", "15.55", "< 2 × 10⁻¹⁶"],
            ["Region: Americas", "+6.35", "0.33", "19.50", "< 2 × 10⁻¹⁶"],
            ["Region: Europe", "+5.38", "0.35", "15.52", "< 2 × 10⁻¹⁶"],
        ],
        title="Table 8. M3, training countries. Residual SE = 3.90 on 2,020 df. R² = 0.836, adj. R² = 0.835. F = 935.",
    )
    body(doc,
         "Reading the coefficients in original units, holding the other terms fixed: an "
         "extra year of schooling is associated with +0.82 years of life; a one-unit rise "
         "in log GDP (a factor of e in dollar GDP) with +1.24 years; ten extra adult deaths "
         "per 1,000 with −0.16 years; one extra HIV death per 1,000 births with −0.44 years. "
         "After all of that, and after region, the Developed dummy is still +1.25 years "
         "(t = 3.85, p = 0.00012). H4 is rejected. Most of the raw 12-year gap is the "
         "companions and the region; about one year is not.")
    body(doc,
         "The region gaps versus Africa, after the companions, run from +4.2 (South-East "
         "Asia) to +6.4 (Americas). That is the part of the African shortfall that schooling, "
         "income, HIV and working-age mortality do not already carry. It is a residual "
         "geography, not a claim that “being African” costs six years.")

    h2(doc, "6.1  Multicollinearity")
    add_figure(doc, "12_vif.jpg",
               "Figure 8. Variance inflation factors for the numeric block of M3. The conventional worry line is VIF = 5.")
    body(doc,
         "Each numeric predictor was regressed on the others; VIF = 1 / (1 − R²). The "
         "largest value is 2.12 (schooling). Nothing in the primary specification is "
         "collinear enough to inflate a standard error into meaninglessness. The careful "
         "exclusions in Section 5.3 did their job.")

    # 7
    h1(doc, "7.  Predictive evaluation: hold-out and cross-validation")
    h2(doc, "7.1  The scoreboard on unseen countries")
    body(doc,
         "H5 is decided here and only here. Every model, including the intercept-only "
         "baseline, is frozen on the 127 training countries and scored on the 56 countries "
         "it has never seen. RMSE is the headline metric because it is in years and because "
         "it punishes large misses. MAE is reported beside it. R² on the test set uses the "
         "test-set mean, so a negative value is possible and is the correct report when a "
         "model is worse than guessing the test average.")

    add_figure(doc, "08_model_compare.jpg",
               "Figure 9. Test-set RMSE on 56 unseen countries. Lower is better. M0 is the honest floor.")
    add_figure(doc, "07_pred_vs_obs.jpg",
               "Figure 10. M3 on the hold-out: predicted versus observed. The dashed line is a perfect prediction.")

    add_table(
        doc,
        ["Model", "Test RMSE", "Test MAE", "Test R²", "Train R²"],
        [
            ["M0 intercept", "9.35", "7.49", "−0.001", "0.000"],
            ["M1 status + year", "7.94", "6.40", "0.278", "0.254"],
            ["M2 core companions", "4.64", "3.43", "0.754", "0.800"],
            ["M3 core + region", "4.16", "3.14", "0.802", "0.836"],
            ["M4 + interaction", "4.16", "3.14", "0.802", "0.836"],
            ["M-stepAIC (+ polio)", "4.00", "3.04", "0.817", "0.843"],
            ["rpart tree", "3.85", "2.77", "0.830", "0.877"],
            ["GAM", "4.12", "2.88", "0.805", "0.882"],
        ],
        title="Table 9. Country-hold-out scoreboard. Primary model highlighted by the narrative: M3.",
    )
    body(doc,
         "M3 cuts the intercept-only test RMSE from 9.35 years to 4.16 years — a 55.5 percent "
         "reduction — and delivers a test R² of 0.802. H5 is rejected. The mean absolute "
         "error is 3.14 years: on a typical unseen country–year the model is about three "
         "years off. Figure 10 shows that the misses are mostly a thicker scatter at the "
         "low end, not a systematic tilt. Developed (navy) points hug the diagonal; "
         "developing (crimson) points are the ones the model can still be several years wrong about.")

    h2(doc, "7.2  Five-fold country cross-validation")
    body(doc,
         "A single hold-out can be lucky. The 127 training countries were therefore cut "
         "into five folds of 25–26 countries. M3 was refit five times, each time on four "
         "folds, and scored on the fifth. This is still a country CV: no country’s years "
         "are split across the fit and the fold score.")

    add_figure(doc, "09_cv_folds.jpg",
               "Figure 11. M3 RMSE in each country fold of the training set. The dashed line is the mean.")

    add_table(
        doc,
        ["Fold", "Countries held out", "Rows", "RMSE", "R²"],
        [
            ["1", "26", "416", "3.76", "0.807"],
            ["2", "26", "416", "4.67", "0.763"],
            ["3", "25", "400", "4.12", "0.796"],
            ["4", "25", "400", "3.47", "0.844"],
            ["5", "25", "400", "4.37", "0.841"],
            ["Mean (sd)", "—", "—", "4.08 (0.48)", "0.810"],
        ],
        title="Table 10. Five-fold country CV of M3, training countries only.",
    )
    body(doc,
         "The CV mean RMSE (4.08) sits within 0.08 years of the hold-out RMSE (4.16). "
         "That agreement is the best news in the validation section: the 4.2-year error "
         "is a property of the model, not of one unlucky draw of 56 countries. Fold 2 is "
         "the noisy one (4.67); fold 4 is the kind one (3.47). A ministry that used this "
         "model should budget for errors in a band around four years, not for a single "
         "point estimate of accuracy.")
    code_block(doc, """set.seed(2026)
folds <- sample(rep(1:5, length.out = n_distinct(train$country)))
# for each fold k:
#   fit M3 on countries whose fold != k
#   score RMSE on countries whose fold == k
# CV mean RMSE = 4.08 years (sd 0.48)""",
               label="Code 7.1 — country-level 5-fold CV.")

    # 8
    h1(doc, "8.  Challenger models")
    body(doc,
         "Linearity is an assumption, not a virtue. Three challengers were fit on the "
         "same training countries and scored on the same unseen countries, so the "
         "comparison is fair.")

    h2(doc, "8.1  stepAIC")
    body(doc,
         "MASS::stepAIC, starting from M3 plus polio coverage and walking both directions "
         "by AIC, keeps polio. Test RMSE falls from 4.16 to 4.00. That is a real but "
         "modest gain. Polio is a bounded percentage that mostly marks health-system "
         "reach; including it does not change the schooling or HIV story. M3 is still "
         "the model whose coefficients we interpret, because it was pre-specified. "
         "M-step is the model we would ship if the only brief were “lowest test RMSE "
         "among linear fits.”")

    h2(doc, "8.2  A regression tree")
    add_figure(doc, "02_tree.jpg",
               "Figure 12. rpart regression tree fit on the training countries (anova split, cp = 0.004).")
    body(doc,
         "The tree is allowed to cut the same predictors wherever the training sample "
         "wants. Its first splits fall on adult mortality and HIV — the two negative "
         "companions — and then on schooling and region. Test RMSE is 3.85 years, the "
         "best number on the scoreboard, with a test R² of 0.830. The cost is "
         "interpretability (a thicket of leaves rather than six slopes) and a larger "
         "train–test gap (train R² 0.877 versus test 0.830), which is the usual tree "
         "tax. The tree is evidence that a purely linear M3 leaves a little signal on "
         "the table at the extremes; it is not a reason to throw M3 away.")

    h2(doc, "8.3  A GAM")
    add_figure(doc, "14_gam_smooths.jpg",
               "Figure 13. Estimated smooths from the GAM challenger (schooling, log GDP, adult mortality, HIV).")
    body(doc,
         "The generalised additive model lets schooling, log GDP, adult mortality and "
         "HIV take smooth, data-driven shapes, and keeps status, year and region as "
         "parametric terms. The smooths in Figure 13 are close to linear on the bulk of "
         "the data, with the curvature that does appear sitting in the HIV and adult-"
         "mortality tails. Test RMSE is 4.12 — essentially M3’s 4.16. The GAM overfits "
         "the training countries more than M3 does (train R² 0.882 versus 0.836) and "
         "does not convert that extra flexibility into a better score on unseen "
         "countries. For this file, linearity of the four companions is a good "
         "approximation, not a crippling one.")

    # 9
    h1(doc, "9.  Diagnostics and assumption checks")
    add_figure(doc, "01_lm_diagnostics.jpg",
               "Figure 14. Base-R four-panel diagnostics for M3 on the training countries.")
    add_figure(doc, "ss_04_diag.jpg",
               "Figure 15. Console capture of VIF, the Breusch–Pagan test and the residual Shapiro–Wilk.")

    h2(doc, "9.1  Residual shape, variance and influence")
    body(doc,
         "The residuals-versus-fitted panel is a horizontal band with a handful of large "
         "negative residuals — short-lived country–years that the linear mean cannot "
         "reach. The normal Q–Q panel bends in both tails. A Shapiro–Wilk test on 2,000 "
         "residual draws rejects Gaussianity (W = 0.990, p = 2.6 × 10⁻¹⁰). A Breusch–Pagan "
         "test of e² on the fitted values rejects constant variance (LM = 46.5, p = 9.4 × "
         "10⁻¹²). None of this is a surprise on an international panel, and none of it "
         "undoes the hold-out RMSE. It does mean that the p-values in Table 8 are "
         "approximate, and that a ministry that wanted interval forecasts should use "
         "country-clustered or bootstrap standard errors rather than the classical ones.")

    add_figure(doc, "13_cooks.jpg",
               "Figure 16. Cook’s distance for every training row. The dashed line is the 4/n rule of thumb.")
    body(doc,
         "The single most influential row is Haiti 2010 — the earthquake year — with a "
         "Cook’s distance of 0.060. A cluster of early-2000s Montenegro and Bosnia rows "
         "follows. One hundred and thirteen rows exceed the liberal 4/n threshold; that "
         "is 5.6 percent of the training sample and is typical of a heavy-tailed "
         "international file rather than of a broken fit. Refitting M3 without Haiti 2010 "
         "moves no headline coefficient by enough to change a sentence in Section 6. The "
         "point is left in.")

    h2(doc, "9.2  Calibration on the hold-out")
    add_figure(doc, "10_test_residuals.jpg",
               "Figure 17. Test residuals against fitted values, coloured by region.")
    add_figure(doc, "11_resid_region.jpg",
               "Figure 18. Test residuals by region. A box on the zero line is a well-calibrated region.")
    body(doc,
         "Figure 17 is the picture that would have killed the model: a curve, or a "
         "funnel that opens only on one side. What we have is a roughly even scatter "
         "around zero, thicker at lower fitted values. Figure 18 asks the same question "
         "by region. The boxes straddle zero. There is no region the model systematically "
         "over- or under-predicts by a margin that would make the 4.2-year RMSE a lie "
         "about that region. The remaining error is mostly within-region, within-status "
         "noise — wars, epidemics, and the extract’s own measurement scars.")

    # 10
    h1(doc, "10.  What the model is good for — and what it is not")
    h2(doc, "10.1  Strengths")
    bullet(doc, "It beats a serious baseline by a lot. Cutting RMSE from 9.4 years to 4.2 years on countries the model has never met is the claim the brief asked for.")
    bullet(doc, "The hold-out and the five-fold country CV agree. The accuracy number is not a split artefact.")
    bullet(doc, "The coefficients are readable in years per year of school, years per log-dollar, years per HIV death. A tree cannot say that sentence.")
    bullet(doc, "VIF is quiet. Nested F-tests justify every rung of the ladder that we kept.")
    bullet(doc, "H1–H5 were written first and all five were rejected in the direction the pictures of Week 2 had led us to expect. The model and the tests tell the same story.")

    h2(doc, "10.2  What it will not do")
    bullet(doc, "It will not tell you what happens if you raise schooling by one year. The +0.82 is an association, holding the other terms fixed in a cross-section of countries. Reverse causality (healthier populations stay in school) is still in the residual.")
    bullet(doc, "It will not give calibrated 95 percent prediction intervals from the classical sigma. Heteroscedasticity and heavy tails are documented.")
    bullet(doc, "It will not travel past 2015 without a fight. COVID-19, and the late-2010s stall in some high-income countries, are outside the window.")
    bullet(doc, "It will not replace a country-specific demographic projection. A four-year typical error is useful for a first look at a country that just entered the file; it is not a UN World Population Prospects substitute.")
    bullet(doc, "Independence is false. Sixteen years from the same country are not sixteen independent draws. The country hold-out respects that for scoring; the OLS standard errors do not. Treat Table 8 as a map of associations, not as a court of law.")

    # 11
    h1(doc, "11.  Improvements worth making next")
    body(doc,
         "The brief asks for potential improvements. The list below is ordered by how "
         "much they would change a decision, not by how fashionable they are.")
    bullet(doc, "Cluster the standard errors by country, or fit a country random intercept (lme4). That is the correct inferential companion to a country hold-out, and it would widen the intervals on schooling and HIV.")
    bullet(doc, "A two-part or quantile model for the lower tail. The largest residuals are short-lived country–years. Predicting the 10th percentile well is a different, and more humanitarian, task than predicting the mean.")
    bullet(doc, "Replace single imputation from Week 1 with multiple imputation and pool the M3 coefficients. The current standard errors pretend the filled Hepatitis B / GDP / population holes are data.")
    bullet(doc, "Add lagged life expectancy or a simple country mean from a previous window if the use-case is forecasting the next year of a known country. That is a different problem from the unseen-country problem solved here, and it would produce much smaller RMSEs — which should not be compared with 4.16.")
    bullet(doc, "External BMI and a repaired GDP series. Week 1 flagged both. A better income number would probably move the Preston coefficient more than a fancier algorithm would.")
    bullet(doc, "The tree’s 3.85 test RMSE is a hint, not a destination. A small stacked model (M3 plus a tree on the residual) or a GAM that spends its smoothness only on HIV and adult mortality would be the disciplined way to harvest that hint without handing the narrative to 20 leaves.")
    bullet(doc, "Spatial terms (neighbours, conflict dummies, a malaria suitability index) for the residual African gap of four to six years that region currently swallows as a lump.")

    # 12
    h1(doc, "12.  Conclusion")
    body(doc,
         "The cleaned WHO panel will tell you, to within about four years, how long a "
         "country the model has never met is likely to live, if you give it schooling, "
         "log income, adult mortality, HIV, a development label, a year and a region. "
         "That sentence is the week’s result. It sits on five rejected hypotheses, a "
         "country-stratified hold-out, a five-fold country CV that agrees with the "
         "hold-out, a variance-inflation check that stayed below 2.2, and two nonlinear "
         "challengers that improved the headline by a few tenths of a year at most.")
    body(doc,
         "The model’s strengths are the ones a methods report should want: a serious "
         "baseline, a split that does not cheat, coefficients a non-statistician can "
         "read, and diagnostics that are reported rather than hidden. Its weaknesses "
         "are equally specific: approximate p-values under heteroscedasticity, a residual "
         "African gap that region absorbs but does not explain, a four-year typical "
         "error that is too large for official forecasting, and an association with "
         "schooling that is not an effect of schooling. Those are the improvements. "
         "They are also the reason the primary model is still a linear one. On this "
         "file, the honest model and the fancy model tell the same story to within a "
         "fraction of a year. The story is the point.")

    # 13
    h1(doc, "13.  References")
    refs = [
        "Breiman, L., Friedman, J., Olshen, R., & Stone, C. (1984). Classification and Regression Trees. Wadsworth.",
        "Breusch, T. S., & Pagan, A. R. (1979). A simple test for heteroscedasticity and random coefficient variation. Econometrica, 47(5), 1287–1294.",
        "Hastie, T., & Tibshirani, R. (1990). Generalized Additive Models. Chapman & Hall.",
        "James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). An Introduction to Statistical Learning (2nd ed.). Springer.",
        "R Core Team (2025). R: A language and environment for statistical computing (version 4.5.0).",
        "Rajarshi, K. Life Expectancy (WHO) [Data set]. Kaggle.",
        "Venables, W. N., & Ripley, B. D. (2002). Modern Applied Statistics with S (4th ed.). Springer.",
        "Welch, B. L. (1947). The generalization of ‘Student’s’ problem when several different population variances are involved. Biometrika, 34, 28–35.",
        "Wood, S. N. (2017). Generalized Additive Models: An Introduction with R (2nd ed.). CRC Press.",
        "World Health Organization. Global Health Observatory. https://www.who.int/data/gho",
    ]
    for rtext in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        set_run_font(p.add_run(rtext), size=10.5, color=SLATE)

    doc.add_page_break()
    h1(doc, "Appendix.  Reproducible code notes")
    body(doc,
         "The executable script is week3_model/scripts/03_stats_and_models.R. It writes "
         "every table in outputs/ and every figure in plots/. The blocks below are the "
         "pieces an examiner needs in order to audit the claims without opening the full "
         "script.")

    h2(doc, "A.1  Metrics")
    code_block(doc, """rmse <- function(y, yhat) sqrt(mean((y - yhat)^2))
mae  <- function(y, yhat) mean(abs(y - yhat))
rsq  <- function(y, yhat) 1 - sum((y - yhat)^2) / sum((y - mean(y))^2)""")

    h2(doc, "A.2  VIF and Breusch–Pagan, without extra packages")
    code_block(doc, """vif_numeric <- function(data, preds) {
  bind_rows(lapply(preds, function(v) {
    fit <- lm(reformulate(setdiff(preds, v), v), data = data)
    data.frame(variable = v, VIF = 1 / (1 - summary(fit)$r.squared))
  }))
}
bp_test <- function(fit) {
  aux <- lm(residuals(fit)^2 ~ fitted(fit))
  stat <- nobs(fit) * summary(aux)$r.squared
  list(LM = stat, p = pchisq(stat, 1, lower.tail = FALSE))
}""")

    h2(doc, "A.3  Challengers")
    code_block(doc, """library(rpart); library(mgcv); library(MASS)
tree <- rpart(f3, data = train, method = "anova",
              control = rpart.control(cp = 0.004, minsplit = 40, xval = 10))
gam_fit <- gam(life_expectancy ~ s(schooling, k = 6) + s(log_gdp, k = 6) +
                 s(adult_mortality, k = 6) + s(hiv_aids, k = 6) +
                 status_developed + year_c + region,
               data = train, method = "REML")
m_step <- stepAIC(lm(update(f3, . ~ . + polio), data = train),
                  direction = "both", trace = FALSE)""")

    para(doc,
         "— End of Week 3 report. All numerical claims were produced by "
         "03_stats_and_models.R on 13 August 2026. —",
         size=10, italic=True, color=MUTED, align="center",
         space_before=16, space_after=6)

    doc.save(DOC_PATH)
    print("wrote", DOC_PATH, "bytes", DOC_PATH.stat().st_size)


if __name__ == "__main__":
    build()
