#!/usr/bin/env python3
"""Week 4 capstone report — one story from three weeks of R analysis."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

WEEK = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
PLOTS = WEEK / "plots_compact"
DOC_PATH = REPO / "reports" / "Week4_Comprehensive_Data_Analysis_Report_WHO_Life_Expectancy.docx"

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
    tb = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        tb.append(el)
    tcPr.append(tb)


def set_left_accent(cell, color="0F2C59", sz="20"):
    tcPr = cell._tc.get_or_add_tcPr()
    tb = OxmlElement("w:tcBorders")
    for edge, s, col in (("top", "4", "E8EEF7"), ("left", sz, color),
                         ("bottom", "4", "E8EEF7"), ("right", "4", "E8EEF7")):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), s)
        el.set(qn("w:color"), col)
        tb.append(el)
    tcPr.append(tb)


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
    set_run_font(p.add_run(text), size=size, bold=bold, italic=italic, color=color)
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
    set_run_font(p.add_run(text), size=16, bold=True, color=NAVY)


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    set_run_font(p.add_run(text), size=13, bold=True, color=TEAL)


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    set_run_font(p.add_run(text), size=12, bold=True, color=NAVY)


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
    set_cell_margins(cell, 52, 52, 82, 82)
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
        set_cell_margins(cell, 30, 30, 44, 44)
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
            set_cell_margins(cell, 26, 26, 44, 44)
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
    set_cell_margins(cell, 60, 60, 88, 88)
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
        "WEEK 4  ·  COMPREHENSIVE DATA ANALYSIS REPORT  ·  WHO LIFE EXPECTANCY"),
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
    set_run_font(fp.add_run("Final report  ·  Weeks 1–3 integrated  ·  Page "),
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

    para(doc, "WEEK 4  ·  FINAL REPORT", size=11, bold=True, color=GOLD,
         align="center", space_before=8, space_after=4)
    para(doc, "How Long Do People Live,\nand What Can the Data Defend?",
         size=22, bold=True, color=NAVY, align="center", space_before=2, space_after=8)
    para(doc,
         "A four-week R programme: clean a public panel, make the structure visible,\n"
         "test the claims, and predict for countries the model has never met",
         size=12, italic=True, color=MUTED, align="center", space_before=0, space_after=12)

    meta = [
        ("Dataset", "WHO Global Health Observatory + UN national accounts, 2000–2015"),
        ("Analysis sample", "183 countries  ·  2,928 country–years  ·  59 modelling columns"),
        ("Week 1", "Cleaning: interpolation, status medians, spike repair, encoding"),
        ("Week 2", "Visual story: dumbbell, slopes, heat map, Preston curve"),
        ("Week 3", "Inference + prediction: country hold-out OLS, CV, tree, GAM"),
        ("Headline result", "Unseen-country RMSE 4.16 years vs 9.35-year baseline (−56%)"),
        ("Software", "R 4.5.0  ·  dplyr / ggplot2 / lattice / rpart / mgcv / MASS"),
        ("Date", "13 August 2026"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta):
        prevent_row_break(t.rows[i])
        c0, c1 = t.rows[i].cells
        shade(c0, "0F2C59"); shade(c1, "F7F4EA" if i % 2 == 0 else "FFFFFF")
        set_borders(c0, "0F2C59", "4"); set_borders(c1, "D0D5DD", "4")
        set_cell_margins(c0, 38, 38, 68, 68); set_cell_margins(c1, 38, 38, 68, 68)
        c0.text = ""; c1.text = ""
        set_run_font(c0.paragraphs[0].add_run(k), size=10, bold=True, color=WHITE)
        set_run_font(c1.paragraphs[0].add_run(v), size=10, color=SLATE)
        c0.width = Inches(1.6); c1.width = Inches(5.5)

    para(doc, "", space_before=8, space_after=2)
    callout(
        doc,
        "How to read this document.",
        "It is not three weekly reports stapled together. It is one argument that took four "
        "weeks to earn. A minister can read the executive summary and Section 8. An examiner "
        "can audit the methods in Sections 4–7. A classmate who does not write R can still "
        "follow the pictures. The code is there so none of the numbers have to be taken on trust."
    )

    doc.add_page_break()
    h1(doc, "Contents")
    for item in [
        "1.  Executive summary",
        "2.  Introduction: the question and the audience",
        "3.  The four-week design",
        "4.  Data preparation (Week 1, integrated)",
        "5.  What the pictures established (Week 2, integrated)",
        "6.  What the tests and the model established (Week 3, integrated)",
        "7.  Results in one place",
        "8.  Discussion: what this means, and for whom",
        "9.  Limitations we are willing to own",
        "10. Lessons, challenges and future work",
        "11. Conclusion",
        "12. References",
        "Appendix.  Selected R that a later analyst would rerun",
    ]:
        para(doc, item, space_before=1, space_after=2)

    # ==================================================================
    h1(doc, "1.  Executive summary")
    body(doc,
         "Between 2000 and 2015 the average country in the WHO Life Expectancy panel "
         "gained almost five years of life. That gain was real, uneven, and largely "
         "visible in advance if you knew a handful of things about the country: how long "
         "children stay in school, how rich it is on a log scale, how many working-age "
         "adults die, how heavy its HIV burden is, which region it sits in, and whether "
         "the extract labels it Developed. This report is the four-week defence of that "
         "sentence.")
    body(doc,
         "Week 1 turned a messy public extract — irregular headers, 2,563 missing cells, "
         "a documented population/GDP merge bug, a 44 percent complete-case hole — into a "
         "2,928 × 59 modelling file with zero missing cells among the original numeric "
         "fields. Week 2 made the structure of that file visible: a twelve-year developed–"
         "developing gap that narrowed by one year; a mixture, not a bell curve; African "
         "recoveries of fifteen to twenty-one years; a Syrian collapse of eight; a Preston "
         "curve that bends. Week 3 asked whether those pictures survive a test the pictures "
         "were not allowed to see. On 56 countries held out of every fit, a pre-specified "
         "linear model predicts life expectancy with an RMSE of 4.16 years against a "
         "9.35-year intercept baseline — a 56 percent reduction — and a test R² of 0.80. "
         "A five-fold country cross-validation agrees (mean RMSE 4.08).")
    body(doc,
         "The coefficients, read as associations and not as effects, say this: an extra "
         "year of schooling travels with +0.82 years of life; a one-unit rise in log GDP "
         "with +1.24 years; one extra HIV death per 1,000 births with −0.44 years. After "
         "those companions and after region, a Developed dummy is still worth +1.25 years. "
         "Most of the raw twelve-year gap is the companions. About one year is not.")
    body(doc,
         "A data-driven approach earned those claims. Complete-case analysis would have "
         "selected on statistical capacity. A random row split would have leaked Germany "
         "into a “prediction” of Germany. A classification cut would have thrown away the "
         "difference between 51 and 67 years. The rest of this report is the audit trail.")

    add_table(
        doc,
        ["Claim the four weeks jointly defend", "Where it is earned"],
        [
            ["The extract is usable only after panel-aware cleaning", "Week 1; Section 4"],
            ["The world is two longevity regimes, 12 years apart", "Week 2 Figures 1–3; H1"],
            ["The world gained ~5 years; poorer countries gained more", "Week 2 trend"],
            ["The largest gains were African HIV recoveries", "Week 2 gainers / heat map"],
            ["School and log income travel with life inside every region", "Week 2 lattice; H3"],
            ["Those associations survive a country the model has never met", "Week 3 hold-out"],
            ["Typical error on an unseen country is about four years", "Week 3 RMSE / CV"],
            ["A residual Developed premium of ~1 year remains", "Week 3 H4 / M3"],
        ],
        title="Table 1. The argument, mapped onto the weeks that earned it.",
    )

    # ==================================================================
    h1(doc, "2.  Introduction: the question and the audience")
    body(doc,
         "Life expectancy at birth is one of the few numbers that a health minister, a "
         "journalist and a statistician can argue about in the same sentence. It compresses "
         "infant survival, working-age death, epidemic burden and the long reach of school "
         "and income into a count of years. The World Health Organization’s Global Health "
         "Observatory, merged with United Nations national accounts, publishes a 2000–2015 "
         "country–year panel that has become a standard teaching extract. This programme "
         "used that extract not because it is tidy — it is not — but because it is important "
         "and because its defects are the kind a working analyst actually meets.")
    body(doc,
         "The question that organises the four weeks is deliberately ordinary: how long do "
         "people live, how did that change, which forces travel with the extra years, and "
         "can those forces predict a country the model has never seen? A diverse audience "
         "hears that question differently. A policymaker wants levers. An examiner wants "
         "a split that does not cheat. A classmate wants a picture that does not require "
         "a glossary. The report therefore keeps three voices in the same document: a "
         "plain-language claim, the figure that makes it visible, and the R that makes it "
         "reproducible.")
    body(doc,
         "The dataset was retained across all four weeks on purpose. Changing extracts "
         "each week would have produced three disconnected homework files. Keeping one "
         "panel lets Week 3’s model be judged against Week 2’s pictures and Week 1’s "
         "cleaning decisions, which is the only way a “comprehensive” report can mean "
         "something other than “long.”")

    # ==================================================================
    h1(doc, "3.  The four-week design")
    add_figure(doc, "00_arc.jpg",
               "Figure 1. Each week answers a question the previous week created.")
    body(doc,
         "Week 1 asked whether the public file could be turned into a rectangle a model "
         "was allowed to see. Week 2 asked what that rectangle looks like to a reader "
         "who will never type ggplot. Week 3 asked whether the patterns in those pictures "
         "survive countries that were not used to draw them. Week 4 asks what sentence "
         "the three answers form, what a decision-maker should do with it, and what we "
         "would do differently if the clock restarted.")
    add_figure(doc, "w1_pipeline.jpg",
               "Figure 2. The Week 1 pipeline, which every later figure and coefficient inherits.")
    body(doc,
         "Two design rules were held constant from the first script to the last. First, "
         "no destructive step is a software default: missingness is treated as a mechanism, "
         "outliers as a mixture of science and merge bugs, and country as an identifier "
         "rather than a 182-column dummy block. Second, validation respects the panel. "
         "A year is not an independent draw from a country. That rule is why Week 3 holds "
         "out countries rather than rows, and why Week 4 refuses to quote a test score "
         "that was earned any other way.")

    # ==================================================================
    h1(doc, "4.  Data preparation (Week 1, integrated)")
    h2(doc, "4.1  What we inherited")
    body(doc,
         "The raw file is 2,938 country–years by 22 columns, 193 countries, calendar years "
         "2000 to 2015. Status is a two-level WHO label. The outcome is life expectancy at "
         "birth. Fourteen of the 22 columns have missing values. Population is empty for "
         "22 percent of rows and for 48 entire countries. Hepatitis B is empty for 19 "
         "percent, GDP for 15 percent. Only 56 percent of rows are complete cases. A "
         "naïve na.omit() would have thrown away 1,289 country–years and selected on the "
         "strength of national statistical systems — exactly the countries whose health "
         "looks better. That is not a cleaning choice. It is a sampling choice, and it "
         "would have silently rewritten every later picture.")

    add_figure(doc, "w1_missing.jpg",
               "Figure 3. Missingness in the raw extract. Population, Hepatitis B and GDP dominate.")

    h2(doc, "4.2  The decisions that later weeks stand on")
    add_figure(doc, "w1_decision.jpg",
               "Figure 4. The missing-value rule applied to every numeric field.")
    body(doc,
         "Ten micro-states appear once, in 2013, with no life-expectancy value. They were "
         "dropped. What remains is a balanced 183 × 16 panel. Covariate holes were filled "
         "first by within-country linear interpolation — the right tool for Alcohol’s "
         "systematic 2015 reporting lag — and then by a development-status median for "
         "series that a country never reported. Missingness flags for population, "
         "Hepatitis B and GDP travel with the file so a later model can test residual "
         "MNAR. The assumption is MAR given country and status. It is an assumption, "
         "not a theorem.")

    add_figure(doc, "w1_impute.jpg",
               "Figure 5. Console confirmation: 2,938 → 2,928 rows, and a completed numeric matrix.")

    body(doc,
         "Outliers were audited with Tukey fences and a |z| > 3 rule, then treated by "
         "domain, not by default. HIV peaks, Indian infant-death counts and Sierra Leone’s "
         "life expectancy near 40 were kept: they are the signal. Six moderate tails were "
         "winsorised at the 1st and 99th percentiles. Population and GDP were repaired "
         "with a local spike rule — a year that differs from both neighbours by more than "
         "a factor of five is the known unit-mixing bug, and it is replaced by the country "
         "median. Genuine growth is far inside that threshold.")
    body(doc,
         "Right-skewed size and money fields received a log1p transform. Nineteen "
         "continuous features were z-scored. Status became a single dummy. Country was "
         "deliberately not one-hot encoded. Year was centred at 2007.5. The deliverable "
         "is life_expectancy_cleaned.csv: 2,928 × 59, original units retained, analysis-"
         "scale columns added, zero missing cells among the core numerics.")

    add_figure(doc, "w1_norm.jpg",
               "Figure 6. Why GDP is logged and then standardised, while schooling is not: "
               "the transform follows the shape, not a habit.")

    add_table(
        doc,
        ["Step", "Rows", "Core missing cells", "What changed"],
        [
            ["Import", "2,938", "2,563", "Irregular headers, mixed types"],
            ["Drop outcome-NA micro-states", "2,928", "~2,543", "10 rows, 10 countries"],
            ["Interpolate within country", "2,928", "1,680", "2015 alcohol; short gaps"],
            ["Status / global median", "2,928", "0", "Never-observed series"],
            ["Winsor + spike repair + transforms", "2,928", "0", "59 columns, modelling-ready"],
        ],
        title="Table 2. Cleaning log. Every later number in this report is computed on the last row.",
    )
    code_block(doc, """# Week 1, abridged — the three decisions Week 3 still depends on
df <- df %>% filter(!is.na(life_expectancy))          # 2938 -> 2928
df <- df %>% group_by(country) %>%
  mutate(across(impute_cols, ~ interp_one(.x, year))) # panel interpolation
# never-observed series: status-group median
# spikes in population / GDP: replace if |log-ratio| to BOTH neighbours > log(5)
# modelling scale: log1p(size) and scale(); status_developed dummy; year_c""",
               label="Code 4.1 — the cleaning inheritance.")

    callout(
        doc,
        "Why Week 4 still cares about Week 1.",
        "If we had complete-cased the file, the hold-out RMSE in Section 6 would describe "
        "a richer, better-measured world than the one the WHO actually published. Cleaning "
        "is not a prelude to analysis. It is the first modelling decision."
    )

    # ==================================================================
    h1(doc, "5.  What the pictures established (Week 2, integrated)")
    body(doc,
         "A cleaned file that nobody can see is not yet an insight. Week 2 turned the "
         "rectangle into a sequence of pictures that a non-technical reader can argue "
         "with. Colour was reserved for status (navy = developed, crimson = developing) "
         "or for region, and was held constant so the reader learned it once. Each chart "
         "answers one question the previous chart left open.")

    h2(doc, "5.1  Two worlds, slowly closing")
    add_figure(doc, "w2_dumbbell.jpg",
               "Figure 7. The opening claim. Pale dots are 2000; navy dots are 2015.")
    body(doc,
         "Developing countries moved from 64.6 to 69.7 years (+5.1). Developed countries "
         "moved from 76.8 to 80.7 (+3.9). The gap shrank from 12.2 years to 11.0. Progress "
         "is real. Convergence is slow. A pie chart of “developed versus developing” would "
         "have hidden the only quantity that matters — the distance in years.")

    add_figure(doc, "w2_trend.jpg",
               "Figure 8. The world gained 4.9 years. The developing line is steeper.")
    add_figure(doc, "w2_hist.jpg",
               "Figure 9. Not a bell curve. Developed countries pile up near 80; developing countries stretch from the 40s to the 80s.")

    h2(doc, "5.2  Who moved")
    add_figure(doc, "w2_gainers.jpg",
               "Figure 10. Nine of the ten largest gains are African. The largest loss is Syria.")
    body(doc,
         "Zimbabwe +21, Eritrea +19, Zambia +18, Botswana +18, Rwanda +18: that is not a "
         "miracle of income. It is what an epidemic looks like when treatment arrives. "
         "Syria −8.1, Libya −5.3, Yemen −2.3: that is what a state looks like when it "
         "breaks. A ranking of 2015 levels (Figure 11) adds the harder sentence: a country "
         "can gain twenty years and still sit at the bottom of the world. The entire "
         "lowest panel is in sub-Saharan Africa. Sierra Leone is still near 51. Germany "
         "is at 85.")

    add_figure(doc, "w2_lollipop.jpg",
               "Figure 11. Highest and lowest national life expectancy in 2015. The two panels barely overlap.")
    add_figure(doc, "w2_heat.jpg",
               "Figure 12. Eighteen countries, sixteen years. Watch Botswana and Rwanda change colour.")

    h2(doc, "5.3  What travels with a long life")
    add_figure(doc, "w2_preston.jpg",
               "Figure 13. The Preston curve, 2015. Extra income buys years when a country is poor, and almost none when it is rich.")
    add_figure(doc, "w2_region.jpg",
               "Figure 14. 2015 regional means. Africa 62.7 years; Europe 77.9. The international gap is, first, an African gap.")
    body(doc,
         "Schooling is the strongest positive companion (r = 0.73) and the slope survives "
         "inside every WHO-style region — it is not an artefact of comparing Europe with "
         "Africa. Log GDP traces the Preston curve: diminishing returns above roughly "
         "$10,000 a head. HIV deaths and adult mortality are the other face of the left "
         "tail. Alcohol’s positive correlation is confounding, not a dose–response. "
         "Population size is irrelevant at the country–year grain, which is why it is "
         "used only as bubble size and never as a regressor.")
    body(doc,
         "These pictures are the hypotheses Week 3 was not allowed to rediscover on the "
         "test set. They are also the reason the primary model contains schooling, log "
         "GDP, adult mortality, HIV, status, year and region, and does not contain BMI, "
         "both child-death counts, or a 182-column country dummy.")

    # ==================================================================
    h1(doc, "6.  What the tests and the model established (Week 3, integrated)")
    h2(doc, "6.1  Hypotheses, written first")
    body(doc,
         "Five claims were written down before the country split was drawn. H1–H3 are "
         "descriptive tests on the full cleaned panel. H4 is a partial-coefficient test "
         "inside the primary regression, estimated on training countries only. H5 is a "
         "predictive claim, evaluated only on held-out countries.")

    add_table(
        doc,
        ["ID", "Null", "Result"],
        [
            ["H1", "Equal mean LE by status", "Reject. Welch t = −47.9, gap 12.1 years, 95% CI [11.6, 12.6]"],
            ["H1-var", "Equal variances", "Reject. F = 5.25. Welch was required"],
            ["H2", "Equal mean LE by region", "Reject. ANOVA F = 750; Kruskal–Wallis χ² = 1,515"],
            ["H3", "r = 0 for school, log GDP, HIV, adult mortality",
             "Reject all four. r = +0.73, +0.67, −0.56, −0.70"],
            ["H4", "Developed dummy = 0 after covariates and region",
             "Reject. +1.25 years, t = 3.85, p = 0.00012"],
            ["H5", "M3 does not beat an intercept baseline on unseen countries",
             "Reject. Test RMSE 4.16 vs 9.35 (−56%)"],
        ],
        title="Table 3. Pre-specified tests. All six nulls are rejected in the direction Week 2 had led us to expect.",
    )

    h2(doc, "6.2  The split that does not cheat")
    body(doc,
         "Each country contributes 16 years. A random 70/30 row split would train on "
         "Germany 2008 and “predict” Germany 2011. That is interpolation inside a country "
         "the model has already met. The split used here holds out entire countries, "
         "stratified on status, seed 2026: 127 countries train, 56 countries are touched "
         "only when a frozen model is scored. Training and test means are 69.30 and 69.07 "
         "years. A good test score cannot be blamed on a shift in the outcome.")

    add_figure(doc, "w3_holdout.jpg",
               "Figure 15. The country split and the hold-out scoreboard, as the console produced them.")

    h2(doc, "6.3  The primary model")
    body(doc,
         "M3 is ordinary least squares of life expectancy on schooling, log GDP, adult "
         "mortality, HIV, a Developed dummy, a centred year and a six-level region "
         "(Africa as reference). It is fit only on the 127 training countries. Nested "
         "F-tests on that sample justify every rung that was kept: status and year "
         "(F = 346), the four companions (F = 1,383), and region (F = 88). A schooling × "
         "status interaction is detectable in-sample (F = 5.81, p = 0.016) and useless "
         "on the hold-out, so it is not promoted.")

    add_figure(doc, "w3_m3.jpg",
               "Figure 16. summary(m3) on the training countries. Adj. R² = 0.835, residual SE = 3.90 years.")
    add_figure(doc, "w3_coef.jpg",
               "Figure 17. M3 coefficients with 95% CIs. Region effects are gaps versus Africa after the companions.")

    add_table(
        doc,
        ["Term (training fit)", "Years of LE", "How to say it in a meeting"],
        [
            ["Schooling, per year", "+0.82", "More school travels with a longer life, holding income and mortality fixed"],
            ["log(1+GDP), per unit", "+1.24", "A factor-of-e rise in income travels with about a year and a quarter"],
            ["HIV deaths, per 1,000 births", "−0.44", "The epidemic is still in the equation after region is controlled"],
            ["Adult mortality, per 1,000", "−0.016", "Working-age death is the other face of short life"],
            ["Developed dummy", "+1.25", "After everything else, the label is still worth about a year (H4)"],
            ["Year, centred", "+0.07", "A small residual secular drift remains"],
            ["Region vs Africa", "+4.2 to +6.4", "A residual geography the companions do not carry"],
        ],
        title="Table 4. The coefficients a non-statistician is allowed to take home. They are associations.",
    )

    h2(doc, "6.4  Prediction on countries the model has never met")
    add_figure(doc, "w3_compare.jpg",
               "Figure 18. Test RMSE on 56 unseen countries. M0 is the honest floor.")
    add_figure(doc, "w3_pred.jpg",
               "Figure 19. M3 on the hold-out. The dashed line is a perfect prediction.")
    add_figure(doc, "w3_cv.jpg",
               "Figure 20. Five-fold country CV of M3 on the training countries. Mean RMSE 4.08 (sd 0.48).")

    add_table(
        doc,
        ["Model", "Test RMSE", "Test MAE", "Test R²", "Role"],
        [
            ["M0 intercept", "9.35", "7.49", "≈ 0", "Baseline"],
            ["M1 status + year", "7.94", "6.40", "0.28", "Label only"],
            ["M2 companions", "4.64", "3.43", "0.75", "No geography"],
            ["M3 + region", "4.16", "3.14", "0.80", "Primary model"],
            ["stepAIC (+ polio)", "4.00", "3.04", "0.82", "Best linear"],
            ["rpart tree", "3.85", "2.77", "0.83", "Best overall, less readable"],
            ["GAM", "4.12", "2.88", "0.81", "Smooths ≈ linear on the bulk"],
        ],
        title="Table 5. Country-hold-out scoreboard. H5 is decided by the M3 row.",
    )
    body(doc,
         "M3 cuts the baseline error by 56 percent. On a typical unseen country–year it "
         "is 3.1 years off (MAE) and 4.2 years off in root-mean-square. The five-fold "
         "country CV mean (4.08) sits within a tenth of a year of the hold-out. That "
         "agreement is the best validation news in the programme: 4.2 years is a property "
         "of the model, not of one unlucky draw of 56 countries.")
    body(doc,
         "The tree is slightly better (3.85) and the GAM is essentially identical (4.12). "
         "Linearity of the four companions is a good approximation. The tree’s edge is a "
         "hint that the extremes are a little non-linear; it is not a reason to hand the "
         "narrative to twenty leaves. M3 remains the model whose coefficients we interpret, "
         "because it was pre-specified and because a minister can read it.")

    h2(doc, "6.5  Diagnostics we did not hide")
    add_figure(doc, "w3_diag.jpg",
               "Figure 21. M3 residual diagnostics on the training countries.")
    body(doc,
         "Residuals are heavy-tailed and heteroscedastic (Breusch–Pagan LM = 46.5, "
         "p = 9 × 10⁻¹²; Shapiro–Wilk on residual draws p = 3 × 10⁻¹⁰). Variance inflation "
         "factors in the numeric block top out at 2.12. The most influential row is Haiti "
         "2010 — the earthquake year. None of this undoes the hold-out RMSE. All of it "
         "means the p-values on the coefficients are approximate, and that a user who "
         "wanted prediction intervals should cluster or bootstrap rather than trust "
         "classical sigma. Independence is false: sixteen years from the same country "
         "are not sixteen draws. The country hold-out respects that for scoring; the "
         "OLS standard errors do not.")

    # ==================================================================
    h1(doc, "7.  Results in one place")
    body(doc,
         "The four weeks produce one empirical picture. It is stated here without the "
         "scaffolding, so a reader who has come this far can take it away whole.")
    bullet(doc, "The usable file is a balanced panel of 183 countries and 16 years, not the 2,938-row extract that was downloaded.")
    bullet(doc, "Mean life expectancy is 69.2 years. Developed country–years average 79.2; developing country–years average 67.1. The gap is 12.1 years and is not a sampling fluctuation.")
    bullet(doc, "Between 2000 and 2015 the world gained 4.9 years. Developing countries gained more (5.1 versus 3.9). The gap narrowed by about 1.2 years.")
    bullet(doc, "The outcome is a mixture, not a normal. Developed countries are a tight club near 80. Developing countries span the 40s to the 80s.")
    bullet(doc, "The largest national gains are African recoveries from the HIV floor. The largest national loss is Syria. In 2015 the entire bottom of the world ranking is still in sub-Saharan Africa.")
    bullet(doc, "Schooling (r = 0.73) and log income (r = 0.67) are the strongest positive companions; adult mortality (r = −0.70) and HIV (r = −0.56) the strongest negative ones. The schooling slope survives inside every region.")
    bullet(doc, "Extra income buys years on the steep part of the Preston curve and almost none on the flat part.")
    bullet(doc, "On countries the model has never met, those companions plus region predict life expectancy with RMSE 4.16 years and R² 0.80, against a 9.35-year baseline.")
    bullet(doc, "After the companions and region, a residual Developed premium of 1.25 years remains. A residual African gap of four to six years remains.")
    bullet(doc, "A tree and a GAM improve the headline by a few tenths of a year. The linear story is the one the file actually contains.")

    # ==================================================================
    h1(doc, "8.  Discussion: what this means, and for whom")
    h2(doc, "8.1  For a health minister")
    body(doc,
         "If the goal is more years of life in the places that have least of them, the "
         "four weeks point to three levers that already moved the 2000–2015 data. Treat "
         "infectious disease — the African recoveries are the largest numbers in the "
         "file. Keep children in school — the slope is visible inside every region, not "
         "only between them. Raise income at the bottom of the Preston curve — a dollar "
         "still buys years below about $1,000 a head, and buys almost none above $10,000. "
         "High-income countries are on the flat part of that curve; another increment of "
         "GDP is not their longevity policy.")
    body(doc,
         "The model will not replace a national statistical office. A typical error of "
         "four years is useful as a first look at a country that just entered the file. "
         "It is not a UN World Population Prospects substitute, and it is not a licence "
         "to announce that raising mean schooling by one year will add 0.82 years of "
         "life. That coefficient is what remains after we hold the other terms fixed in "
         "a cross-section. Healthier populations also stay in school. The report uses "
         "the verb “travels with” on purpose.")

    h2(doc, "8.2  For an analyst inheriting the file")
    body(doc,
         "Do not complete-case it. Do not one-hot-encode country. Do not put infant "
         "deaths and under-five deaths in the same linear predictor. Do not treat the "
         "published BMI field as adult mean BMI. Do not score a model on random years "
         "of countries it has already met and call the number a test RMSE. Do not ship "
         "classical prediction intervals from a fit whose residuals fail a variance "
         "test. Those are the negative lessons. The positive one is that a short, pre-"
         "specified linear model, validated at the level the data were generated, "
         "already captures four-fifths of the between-country variation in this window.")

    h2(doc, "8.3  Why a data-driven approach was worth the four weeks")
    body(doc,
         "None of the headline claims required a neural network. They did require a "
         "refusal to let software defaults make scientific decisions. The 12-year gap "
         "is obvious in a table; the fact that it is mostly schooling, income, HIV and "
         "working-age death, with a one-year residual premium and a four-to-six-year "
         "residual African gap, is not. That decomposition is what the model is for. "
         "The pictures are what stop the decomposition from being believed too quickly. "
         "The hold-out is what stops the pictures from being the test. Together they "
         "are a data-driven argument rather than a dashboard.")

    # ==================================================================
    h1(doc, "9.  Limitations we are willing to own")
    bullet(doc, "Unweighted means. China and Kiribati pull the “world” line equally. A population-weighted world mean would sit closer to the large developing countries.")
    bullet(doc, "Single imputation. Week 3’s standard errors treat the filled holes as data. Multiple imputation would widen them, especially on GDP.")
    bullet(doc, "MAR is convenient. If countries that stop reporting Hepatitis B are exactly those whose coverage is collapsing, the status median is too optimistic.")
    bullet(doc, "The Developed / Developing label is the extract’s own, including known oddities (Finland and Greece coded Developing). Recoding them would not move a headline number at the precision reported here.")
    bullet(doc, "GDP and population still carry scars from the public merge. The Preston scatter is a shape, not a precise elasticity.")
    bullet(doc, "BMI was never given a serious chart or a coefficient. That is a limitation of the extract, and refusing to decorate a broken variable is a feature of the analysis.")
    bullet(doc, "Independence is false. Clustered or multilevel standard errors would be the correct inferential companion to the country hold-out.")
    bullet(doc, "The window ends in 2015. Nothing here is a picture of COVID-19, of the late-2010s stall in some high-income countries, or of the most recent WHO life tables.")
    bullet(doc, "Association is not effect. No instrumental variable, difference-in-differences or lagged structure is claimed.")

    # ==================================================================
    h1(doc, "10.  Lessons, challenges and future work")
    h2(doc, "10.1  Lessons learned")
    body(doc,
         "The first lesson is that the interesting defects in a public health file are "
         "structural. Missingness clustered by country. Population jumped by a factor of "
         "a hundred between adjacent years. Complete-case analysis was the most tempting "
         "and the most biased option on the page. Treating those as “data quality issues "
         "to mention in an appendix” would have produced a prettier and a worse report.")
    body(doc,
         "The second lesson is that a printed page can still be dynamic. Small multiples, "
         "slope charts, heat maps and connected trajectories show change without a play "
         "button. The third is that a four-year RMSE on unseen countries is both a success "
         "against a nine-year baseline and a failure as an official forecast, and that "
         "both readings belong in the same paragraph. The fourth is that the fancy model "
         "and the honest model agreed. On this file, that agreement is the finding.")

    h2(doc, "10.2  Challenges overcome")
    bullet(doc, "Irregular headers that would have silently broken every unquoted selection. Snake-case mapping was the first line of the first script and was never renegotiated.")
    bullet(doc, "A 44 percent complete-case hole. Panel interpolation plus a status median kept the rectangle without inventing a Hepatitis B series from the global mean.")
    bullet(doc, "The population/GDP unit-mixing bug (1,256 implausible population jumps). A local spike rule targeted the artefact without flattening China.")
    bullet(doc, "The temptation of a row-wise train/test split. Holding out countries is less convenient and is the only split that matches the scientific claim.")
    bullet(doc, "A damaged BMI field that produced a respectable-looking correlation. The field was kept in the file and refused a role in the model. Pretty scatters of broken variables are worse than no scatter.")
    bullet(doc, "Communicating to more than one audience in one DOC file. The compromise is a three-part caption discipline — why this chart, how to read it, what it says — inherited from Week 2 and used whenever a figure has to stand alone.")

    h2(doc, "10.3  Recommendations for further analysis")
    body(doc,
         "The next pieces of work, ordered by whether they would change a decision rather "
         "than by fashion:")
    bullet(doc, "Cluster standard errors by country, or fit a country random intercept. This is the correct inferential twin of the hold-out, and it would widen the intervals on schooling and HIV.")
    bullet(doc, "Replace Week 1’s single imputation with multiple imputation and pool M3. The current standard errors are too confident.")
    bullet(doc, "A lower-tail model — quantile regression at the 10th percentile, or a two-part specification — because the largest residuals are short-lived country–years, and that is the humanitarian end of the file.")
    bullet(doc, "A small stacked model (M3 plus a tree on the residual) to harvest the tree’s 0.3-year edge without handing the narrative to the leaves.")
    bullet(doc, "External BMI (NCD-RisC) and a repaired GDP series. Better inputs will move the Preston coefficient more than a fancier algorithm will.")
    bullet(doc, "Spatial and conflict terms for the residual African gap of four to six years that region currently swallows as a lump.")
    bullet(doc, "An update through the COVID years. The 2000–2015 story is a recovery story. The next decade may not be.")
    bullet(doc, "If the use-case is next-year forecasting for a known country, add a lagged outcome. That is a different problem, and its RMSE should never be compared with 4.16.")

    # ==================================================================
    h1(doc, "11.  Conclusion")
    body(doc,
         "Four weeks of work on one public panel produced a file, a story and a number. "
         "The file is a 2,928-row rectangle that no longer asks a model to invent a "
         "country’s entire Hepatitis B history from the world mean, and no longer asks "
         "a plot to treat a 100-fold population jump as demography. The story is that "
         "the world gained five years, that the remaining gap is mostly school and money "
         "and working-age death and an epidemic and a region, and that about one year "
         "of a Developed label is still left over. The number is 4.16: the years of "
         "life expectancy by which a short linear model misses a country it has never "
         "met, against a 9.35-year guess that ignores everything.")
    body(doc,
         "That is what a data-driven approach bought. It did not buy a causal effect of "
         "schooling, a forecast for 2026, or a reason to prefer a tree to a sentence a "
         "minister can repeat. It bought a chain of decisions that can be audited — "
         "from the interpolation rule to the country split to the unused interaction — "
         "and a set of pictures that still work if the R is ignored. The challenges "
         "were the usual ones that matter: missingness that is a mechanism, outliers "
         "that are a mixture of science and a merge, a split that is easy to get wrong, "
         "and the permanent temptation to decorate a broken variable. The future work "
         "is equally specific. Cluster the errors. Impute more than once. Model the "
         "lower tail. Update the window. Do not, as a first move, reach for a more "
         "elaborate algorithm. On this file the honest model and the fancy model "
         "already agree, and the agreement is the result.")

    # ==================================================================
    h1(doc, "12.  References")
    refs = [
        "Breiman, L., Friedman, J., Olshen, R., & Stone, C. (1984). Classification and Regression Trees. Wadsworth.",
        "Cairo, A. (2016). The Truthful Art. New Riders.",
        "Hastie, T., & Tibshirani, R. (1990). Generalized Additive Models. Chapman & Hall.",
        "James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). An Introduction to Statistical Learning (2nd ed.). Springer.",
        "Preston, S. H. (1975). The changing relation between mortality and level of economic development. Population Studies, 29(2), 231–248.",
        "R Core Team (2025). R: A language and environment for statistical computing (version 4.5.0).",
        "Rajarshi, K. Life Expectancy (WHO) [Data set]. Kaggle. https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who",
        "Rubin, D. B. (1976). Inference and missing data. Biometrika, 63(3), 581–592.",
        "Tukey, J. W. (1977). Exploratory Data Analysis. Addison-Wesley.",
        "Welch, B. L. (1947). The generalization of ‘Student’s’ problem when several different population variances are involved. Biometrika, 34, 28–35.",
        "Wickham, H. (2016). ggplot2: Elegant Graphics for Data Analysis (2nd ed.). Springer.",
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
    h1(doc, "Appendix.  Selected R that a later analyst would rerun")
    body(doc,
         "The three executable scripts remain the source of truth: "
         "week1_r_analysis/scripts/01_data_cleaning_eda.R, "
         "week2_viz/scripts/02_visualizations.R, and "
         "week3_model/scripts/03_stats_and_models.R. The blocks below are the pieces "
         "that implement the three decisions a later analyst is most likely to want "
         "to reuse or to challenge.")

    h2(doc, "A.1  Panel interpolation")
    code_block(doc, """interp_one <- function(x, yr) {
  ok <- !is.na(x)
  if (sum(ok) == 0) return(x)
  if (sum(ok) == 1) return(rep(x[ok][1], length(x)))
  approx(x = yr[ok], y = x[ok], xout = yr, rule = 2)$y
}""")

    h2(doc, "A.2  Country-stratified hold-out and metrics")
    code_block(doc, """set.seed(2026)
train_key <- df %>% distinct(country, status) %>%
  group_by(status) %>% slice_sample(prop = 0.70)
train <- df %>% filter(country %in% train_key$country)
test  <- df %>% filter(!country %in% train_key$country)

rmse <- function(y, yhat) sqrt(mean((y - yhat)^2))
mae  <- function(y, yhat) mean(abs(y - yhat))
rsq  <- function(y, yhat)
  1 - sum((y - yhat)^2) / sum((y - mean(y))^2)""")

    h2(doc, "A.3  Primary model and the hold-out score")
    code_block(doc, """f3 <- life_expectancy ~ schooling + log_gdp + adult_mortality +
                         hiv_aids + status_developed + year_c + region
m3 <- lm(f3, data = train)
rmse(test$life_expectancy, predict(m3, test))   # 4.16 years
rsq(test$life_expectancy,  predict(m3, test))   # 0.802""")

    para(doc,
         "— End of the four-week report. Every figure and every numerical claim was "
         "produced by the Week 1–3 R scripts and assembled on 13 August 2026. —",
         size=10, italic=True, color=MUTED, align="center",
         space_before=16, space_after=6)

    doc.save(DOC_PATH)
    print("wrote", DOC_PATH, "bytes", DOC_PATH.stat().st_size)


if __name__ == "__main__":
    build()
