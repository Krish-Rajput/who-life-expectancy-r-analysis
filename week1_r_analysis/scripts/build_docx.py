#!/usr/bin/env python3
"""Build the Week 1 comprehensive Word report."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu, Twips, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsdecls
from docx.oxml import OxmlElement
from datetime import date

WEEK = Path(__file__).resolve().parents[1]
REPO = Path(__file__).resolve().parents[2]
ROOT = WEEK
PLOTS = WEEK / "plots_compact"
OUTS = WEEK / "outputs"


def plot_path(name: str) -> Path:
    """Resolve a figure in the compact folder (jpg preferred, then png)."""
    stem = Path(name).stem
    for ext in (".jpg", ".jpeg", ".png"):
        cand = PLOTS / f"{stem}{ext}"
        if cand.exists():
            return cand
    raise FileNotFoundError(name)
DOC_PATH = REPO / "reports" / "Week1_Data_Cleaning_Preliminary_Analysis_WHO_Life_Expectancy.docx"

NAVY = RGBColor(0x0F, 0x2C, 0x59)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
SLATE = RGBColor(0x2D, 0x37, 0x48)
GOLD = RGBColor(0xC9, 0xA2, 0x27)
MUTED = RGBColor(0x4A, 0x55, 0x68)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RULE = "0F2C59"


def shade(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_borders(cell, color="D0D5DD", sz="4"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_left_accent(cell, color="0F2C59", sz="18"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    spec = {
        "top": ("single", "4", "E8EEF7"),
        "left": ("single", sz, color),
        "bottom": ("single", "4", "E8EEF7"),
        "right": ("single", "4", "E8EEF7"),
    }
    for edge, (val, s, col) in spec.items():
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), s)
        el.set(qn("w:color"), col)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def prevent_row_break(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_run_font(run, name="Calibri", size=11, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def add_num_pages(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " NUMPAGES "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def para(doc, text, style=None, size=11, bold=False, italic=False, color=SLATE,
         align="left", space_before=6, space_after=8, first_line=0, name="Calibri"):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if first_line:
        p.paragraph_format.first_line_indent = Cm(first_line)
    p.alignment = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }[align]
    run = p.add_run(text)
    set_run_font(run, name=name, size=size, bold=bold, italic=italic, color=color)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), RULE)
    pBdr.append(bottom)
    pPr.append(pBdr)
    run = p.add_run(text)
    set_run_font(run, name="Calibri", size=16, bold=True, color=NAVY)
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(13)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    set_run_font(run, name="Calibri", size=13, bold=True, color=TEAL)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, name="Calibri", size=12, bold=True, color=NAVY)
    return p


def body(doc, text):
    return para(doc, text, size=11, color=SLATE, align="justify",
                space_before=2, space_after=8)


def caption(doc, text):
    return para(doc, text, size=9, italic=True, color=MUTED,
                align="center", space_before=3, space_after=10)


def bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(1.0 + 0.5 * level)
    # clear default run if any
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=11, color=SLATE)
    else:
        run = p.add_run(text)
        set_run_font(run, size=11, color=SLATE)
    return p


def add_figure(doc, path, cap, width=6.3):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    caption(doc, cap)


def code_block(doc, text, label=None):
    if label:
        para(doc, label, size=9, bold=True, italic=True, color=NAVY,
             space_before=8, space_after=2)
    table = doc.add_table(rows=1, cols=1)
    table.autofit = True
    cell = table.cell(0, 0)
    shade(cell, "F4F1EA")
    set_left_accent(cell, "0F2C59", "20")
    set_cell_margins(cell, top=60, bottom=60, left=90, right=90)
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(text.rstrip("\n"))
    set_run_font(run, name="Consolas", size=8, color=RGBColor(0x1A, 0x20, 0x2C))
    # keep together
    prevent_row_break(table.rows[0])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(4)
    return table


def add_table(doc, headers, rows, col_widths=None, title=None):
    if title:
        para(doc, title, size=9, bold=True, italic=True, color=NAVY,
             space_before=8, space_after=3, align="left")
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    hdr = table.rows[0]
    prevent_row_break(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        shade(cell, "0F2C59")
        set_borders(cell, "0F2C59", "4")
        set_cell_margins(cell, 35, 35, 50, 50)
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(str(h))
        set_run_font(run, size=8.5, bold=True, color=WHITE)
    for r_i, row in enumerate(rows):
        wr = table.rows[r_i + 1]
        prevent_row_break(wr)
        bg = "FFFFFF" if r_i % 2 == 0 else "E8EEF7"
        for c_i, val in enumerate(row):
            cell = wr.cells[c_i]
            shade(cell, bg)
            set_borders(cell, "D0D5DD", "4")
            set_cell_margins(cell, 30, 30, 50, 50)
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            set_run_font(run, size=8.5, color=SLATE)
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(6)
    return table


def callout(doc, title, text, color_hex="0E7C7B"):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade(cell, "F0F7F7")
    set_left_accent(cell, color_hex, "24")
    set_cell_margins(cell, 70, 70, 100, 100)
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(title + "  ")
    set_run_font(r, size=10, bold=True, color=TEAL)
    r2 = p.add_run(text)
    set_run_font(r2, size=10, color=SLATE)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    prevent_row_break(table.rows[0])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(4)
    spacer.paragraph_format.space_after = Pt(6)


def setup_doc():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Cm(1.9)
    section.right_margin = Cm(1.9)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)
    section.header_distance = Cm(0.7)
    section.footer_distance = Cm(0.6)

    # header
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.clear()
    r = hp.add_run("WEEK 1 TASK  ·  DATA CLEANING AND PRELIMINARY ANALYSIS WITH R")
    set_run_font(r, size=8, bold=True, color=NAVY)
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # gold rule under header
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "C9A227")
    pBdr.append(bottom)
    pPr.append(pBdr)

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.clear()
    r = fp.add_run("WHO Life Expectancy Panel, 2000–2015   ·   Confidential academic submission   ·   Page ")
    set_run_font(r, size=8, color=MUTED)
    add_page_number(fp)
    r2 = fp.add_run(" of ")
    set_run_font(r2, size=8, color=MUTED)
    add_num_pages(fp)
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return doc


def build():
    doc = setup_doc()

    # ======================================================================
    # COVER
    # ======================================================================
    # suppress header on first page visually by adding cover content
    banner = plot_path("cover_banner.png")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(10)
    p.add_run().add_picture(str(banner), width=Inches(7.4))

    para(doc, "WEEK 1 TASK", size=11, bold=True, color=GOLD,
         align="center", space_before=8, space_after=4)
    para(doc, "Data Cleaning and Preliminary Analysis\nof the WHO Life Expectancy Dataset",
         size=22, bold=True, color=NAVY, align="center", space_before=2, space_after=8)
    para(doc,
         "A reproducible R workflow covering missing-value treatment, outlier detection,\n"
         "normalisation, categorical encoding, and exploratory statistical analysis",
         size=12, italic=True, color=MUTED, align="center", space_before=0, space_after=14)

    meta = [
        ("Dataset", "WHO Global Health Observatory + United Nations national accounts"),
        ("Public extract", "Kaggle — kumarajarshi/life-expectancy-who"),
        ("Unit of analysis", "Country–year panel  (193 countries, 2000–2015)"),
        ("Raw sample", "2,938 rows  ×  22 columns"),
        ("Analysis sample", "2,928 rows  ×  59 columns  (183 countries)"),
        ("Software", "R 4.5.0  (dplyr, ggplot2, tidyr, readr, corrplot)"),
        ("Date", "13 August 2026"),
        ("Document type", "Methods report with embedded code, console output and figures"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta):
        prevent_row_break(t.rows[i])
        c0, c1 = t.rows[i].cells
        shade(c0, "0F2C59")
        shade(c1, "F7F4EA" if i % 2 == 0 else "FFFFFF")
        set_borders(c0, "0F2C59", "4")
        set_borders(c1, "D0D5DD", "4")
        set_cell_margins(c0, 45, 45, 80, 80)
        set_cell_margins(c1, 45, 45, 80, 80)
        c0.text = ""
        c1.text = ""
        p0 = c0.paragraphs[0]
        r = p0.add_run(k)
        set_run_font(r, size=10, bold=True, color=WHITE)
        p1 = c1.paragraphs[0]
        r = p1.add_run(v)
        set_run_font(r, size=10, color=SLATE)
        c0.width = Inches(1.7)
        c1.width = Inches(5.4)

    para(doc, "", space_before=10, space_after=4)
    callout(
        doc,
        "How to read this report.",
        "Every cleaning decision is stated, justified, and evidenced with the R that produced it. "
        "Shaded blocks are executable code or verbatim console output. Figures are generated by the "
        "same script (01_data_cleaning_eda.R). The cleaned analysis file is "
        "life_expectancy_cleaned.csv (2,928 × 59)."
    )

    doc.add_page_break()

    # ======================================================================
    # TOC
    # ======================================================================
    h1(doc, "Contents")
    toc = [
        ("1.", "Introduction and objectives"),
        ("2.", "Dataset overview and data dictionary"),
        ("3.", "Computing environment and reproducibility"),
        ("4.", "Initial inspection with base-R diagnostics"),
        ("5.", "Data-quality assessment"),
        ("6.", "Cleaning methodology"),
        ("    6.1", "Guiding principles"),
        ("    6.2", "Column standardisation"),
        ("    6.3", "Missing-value treatment"),
        ("    6.4", "Outlier detection and treatment"),
        ("    6.5", "Transformations and normalisation"),
        ("    6.6", "Encoding of categorical variables"),
        ("7.", "Exploratory analysis"),
        ("    7.1", "Univariate structure of life expectancy"),
        ("    7.2", "Time trends"),
        ("    7.3", "Correlation structure"),
        ("    7.4", "Key bivariate relationships"),
        ("    7.5", "Country rankings"),
        ("    7.6", "Preliminary inference"),
        ("8.", "Initial insights and implications"),
        ("9.", "Limitations, ethics and next steps"),
        ("10.", "Conclusion"),
        ("11.", "References"),
        ("Appendix A.", "Selected R code (annotated)"),
        ("Appendix B.", "Supplementary tables"),
    ]
    for num, title in toc:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(f"{num}   {title}")
        set_run_font(r, size=11, color=SLATE, bold=not num.startswith(" "))

    h2(doc, "List of figures")
    figs = [
        "Figure 1. End-to-end cleaning and analysis pipeline",
        "Figure 2. RStudio console: import, str() and panel dimensions",
        "Figure 3. RStudio console: missingness profile and summary()",
        "Figure 4. Missingness by variable (bar chart)",
        "Figure 5. Missingness matrix (file order)",
        "Figure 6. Development-status mix of country–years",
        "Figure 7. Missing-value decision tree",
        "Figure 8. RStudio console: imputation confirmation",
        "Figure 9. Distributional impact of imputation",
        "Figure 10. Boxplots of key variables by status",
        "Figure 11. Life-expectancy violin/box by status",
        "Figure 12. Effect of log and normalisation transforms",
        "Figure 13. Life-expectancy distribution by status",
        "Figure 14. Mean life expectancy over time, 2000–2015",
        "Figure 15. Pearson correlation matrix",
        "Figure 16. Ranked correlations with life expectancy",
        "Figure 17. Schooling versus life expectancy",
        "Figure 18. Preston curve: GDP versus life expectancy",
        "Figure 19. Adult mortality versus life expectancy",
        "Figure 20. HIV/AIDS deaths versus life expectancy",
        "Figure 21. BMI versus life expectancy (quality caveat)",
        "Figure 22. Immunization coverage densities",
        "Figure 23. Thinness versus income composition of resources",
        "Figure 24. Highest and lowest national life expectancy, 2011–2015",
        "Figure 25. RStudio console: Welch t-test and OLS",
        "Figure 26. OLS residual diagnostics",
        "Figure 27. OLS coefficient estimates with 95% CIs",
    ]
    for f in figs:
        para(doc, f, size=10, color=MUTED, space_before=0, space_after=1)

    h2(doc, "List of tables")
    tabs = [
        "Table 1. Data dictionary for the 22 published fields",
        "Table 2. Missingness ranked by variable",
        "Table 3. Countries with an entire series unobserved",
        "Table 4. Descriptive statistics on the raw extract",
        "Table 5. Life expectancy by development status (raw)",
        "Table 6. Cleaning log (row, column and missing-cell counts)",
        "Table 7. Tukey IQR and |z| > 3 outlier audit",
        "Table 8. Encoding and transform inventory",
        "Table 9. Annual mean life expectancy, 2000–2015",
        "Table 10. Pearson correlations with life expectancy",
        "Table 11. Highest and lowest national means, 2011–2015",
        "Table 12. OLS coefficient snapshot",
        "Table 13. Clean-sample descriptive statistics",
    ]
    for tname in tabs:
        para(doc, tname, size=10, color=MUTED, space_before=0, space_after=1)

    doc.add_page_break()

    # ======================================================================
    # 1. INTRODUCTION
    # ======================================================================
    h1(doc, "1.  Introduction and objectives")
    body(doc,
         "This report documents a complete Week 1 workflow: the selection of a publicly available "
         "dataset that is messy enough to reward careful cleaning, a fully specified treatment of "
         "missing values, outliers, scale and encoding, and a first-pass exploratory analysis in R. "
         "The brief asks for approximately 30–35 hours of work and for a professional document that "
         "embeds code, output and visual evidence. The pages that follow are that document.")
    body(doc,
         "Life expectancy at birth is one of the few outcome measures that is both universally "
         "reported and substantively meaningful. It compresses infant survival, adult mortality, "
         "epidemic burden and the long reach of education and income into a single number of years. "
         "The World Health Organization’s Global Health Observatory, merged with United Nations "
         "national-accounts series, publishes a 2000–2015 country–year panel that has become a "
         "standard teaching extract (the so-called “WHO Life Expectancy” file). The extract is "
         "attractive for a cleaning assignment precisely because it is not tidy: headers contain "
         "irregular whitespace, 14 of 22 columns have missing values, population and GDP are "
         "contaminated by unit-mixing, several immunization records look truncated, and the "
         "Developed / Developing label is applied inconsistently.")
    body(doc,
         "The analytical objective of the week is not to fit a definitive predictive model. It is "
         "to produce a modelling-ready rectangle of data and to learn, from that rectangle, what "
         "the dominant empirical regularities are. Four questions organise the work.")
    bullet(doc, "What is the structure of the raw file, and which defects are structural rather than random?")
    bullet(doc, "How should missingness be treated so that we neither discard 44 percent of the panel nor invent values that the data-generating process could not have produced?")
    bullet(doc, "Which extremes are scientifically meaningful (HIV mortality in southern Africa; the population of China) and which are artefacts (a 100-fold year-to-year population jump)?")
    bullet(doc, "After cleaning, what are the first-order associations with life expectancy, and how large is the developed–developing gap once schooling, income and mortality are held constant?")

    h2(doc, "1.1  Scope of the deliverable")
    body(doc,
         "Section 2 introduces the dataset and a full data dictionary. Section 3 records the "
         "computing environment. Section 4 reproduces the required base-R diagnostics "
         "(str(), summary(), dim(), head()). Section 5 is a systematic quality audit. Section 6 "
         "is the cleaning methodology — missing values, outliers, normalisation and encoding — "
         "with an explicit rationale for every choice. Section 7 is the exploratory analysis. "
         "Section 8 collects the insights. Sections 9–11 close with limitations, a conclusion and "
         "references. Two appendices carry annotated R and supplementary tables.")

    add_figure(doc, plot_path("pipeline_flowchart.png"),
               "Figure 1. End-to-end cleaning and analysis pipeline executed by 01_data_cleaning_eda.R.",
               width=6.5)

    # ======================================================================
    # 2. DATASET
    # ======================================================================
    h1(doc, "2.  Dataset overview and data dictionary")
    h2(doc, "2.1  Provenance")
    body(doc,
         "The file Life_Expectancy_Data.csv is the public teaching extract assembled from the WHO "
         "Global Health Observatory (health, immunization and mortality indicators) and the United "
         "Nations (GDP and population). The canonical public listing is the Kaggle dataset "
         "“Life Expectancy (WHO)” published by Kumar Rajarshi. The copy used here was retrieved "
         "from a GitHub mirror of that extract so that the analysis is bit-reproducible without a "
         "Kaggle credential. The file contains 2,938 country–year rows and 22 columns covering "
         "the calendar years 2000 through 2015 for 193 countries and territories.")
    body(doc,
         "The extract was chosen over tidier alternatives (for example the palmerpenguins toy "
         "frame, or a complete-case Titanic file) because it satisfies the brief’s complexity "
         "requirement in a single rectangle: mixed types, clustered missingness, documented "
         "integrity defects, a genuine panel structure, and a substantively important outcome. "
         "A 30-hour cleaning exercise on a dataset that is already clean would be theatre.")

    h2(doc, "2.2  Why the complexities matter")
    bullet(doc, "Missingness is not sprinkled at random. Population is absent for 48 entire countries; Hepatitis B is missing for 18.8 percent of rows and clusters in weaker statistical systems; Alcohol is systematically missing in 2015 because of a WHO reporting lag.")
    bullet(doc, "Categorical and numeric fields sit side by side. Status is a two-level development label; Country is a 193-level identifier; the remaining 19 fields are numeric, several of them counts, several of them bounded percentages, several of them money or people.")
    bullet(doc, "Scale differs by six orders of magnitude (HIV/AIDS deaths of 0.1 per 1,000 versus populations above one billion), so any later model will need a transform or a standardisation.")
    bullet(doc, "The panel is almost, but not quite, balanced: 183 countries have all 16 years; 10 micro-states appear only in 2013 and have no life-expectancy value at all.")

    h2(doc, "2.3  Data dictionary")
    body(doc,
         "Table 1 is the dictionary used throughout the rest of the report. Original headers are "
         "shown as published (including the irregular spacing that Section 6.2 removes). Units "
         "follow the WHO GHO and UN metadata.")

    add_table(
        doc,
        ["Clean name", "Original header", "Type", "Role / unit"],
        [
            ["country", "Country", "character", "Entity identifier (193 levels)"],
            ["year", "Year", "integer", "Calendar year, 2000–2015"],
            ["status", "Status", "factor", "Developed / Developing (WHO label)"],
            ["life_expectancy", "Life expectancy ", "numeric", "Outcome: years at birth"],
            ["adult_mortality", "Adult Mortality", "integer", "Deaths 15–60 per 1,000"],
            ["infant_deaths", "infant deaths", "integer", "Infant deaths per 1,000 pop."],
            ["alcohol", "Alcohol", "numeric", "Litres of pure alcohol / capita"],
            ["percentage_expenditure", "percentage expenditure", "numeric", "Health exp. as % of GDP / capita"],
            ["hepatitis_b", "Hepatitis B", "integer", "HepB3 coverage, % of 1-year-olds"],
            ["measles", "Measles ", "integer", "Reported cases per 1,000 pop."],
            ["bmi", " BMI ", "numeric", "Mean body-mass index (see caveat)"],
            ["under_five_deaths", "under-five deaths ", "integer", "Deaths under 5 per 1,000 pop."],
            ["polio", "Polio", "integer", "Pol3 coverage, % of 1-year-olds"],
            ["total_expenditure", "Total expenditure", "numeric", "Gov. health exp. % of total gov. exp."],
            ["diphtheria", "Diphtheria ", "integer", "DTP3 coverage, % of 1-year-olds"],
            ["hiv_aids", "HIV/AIDS", "numeric", "Deaths per 1,000 live births"],
            ["gdp", "GDP", "numeric", "GDP per capita, current USD"],
            ["population", "Population", "numeric", "National population (UN)"],
            ["thinness_1_19", " thinness  1-19 years", "numeric", "Prevalence, ages 1–19"],
            ["thinness_5_9", " thinness 5-9 years", "numeric", "Prevalence, ages 5–9"],
            ["income_composition", "Income composition of resources", "numeric", "UNDP HDI income index, 0–1"],
            ["schooling", "Schooling", "numeric", "Mean years of schooling"],
        ],
        title="Table 1. Data dictionary for the 22 published fields.",
    )

    callout(
        doc,
        "BMI caveat.",
        "The published BMI series ranges from 1.0 to 87.3. Adult mean BMI cannot be 1, and a "
        "national mean of 87 is physiologically impossible. The field appears to mix child and "
        "adult series and to contain coding errors. It is retained for completeness and is "
        "discussed as a quality defect, not as a clean anthropometric measure."
    )

    h2(doc, "2.4  Panel structure")
    body(doc,
         "A balanced 193 × 16 panel would contain 3,088 rows. The file has 2,938, a shortfall of "
         "150. The shortfall is entirely explained by ten micro-states and territories that appear "
         "only once, in 2013, and that have no life-expectancy (and almost no covariate) record: "
         "Cook Islands, Dominica, Marshall Islands, Monaco, Nauru, Niue, Palau, Saint Kitts and "
         "Nevis, San Marino and Tuvalu. The remaining 183 countries form a perfectly balanced "
         "16-year panel. After those ten rows are removed, the analysis sample is 2,928 rows "
         "(183 × 16) on 32 Developed and 151 Developing countries, or 512 and 2,416 country–years.")

    # ======================================================================
    # 3. ENVIRONMENT
    # ======================================================================
    h1(doc, "3.  Computing environment and reproducibility")
    body(doc,
         "All numerical results in this document were produced by a single R script, "
         "week1_r_analysis/scripts/01_data_cleaning_eda.R, running under R 4.5.0 on Debian "
         "GNU/Linux. The script writes every table as CSV, every figure as PNG, and every "
         "console block as a text transcript under week1_r_analysis/outputs/. Re-running the "
         "script regenerates the evidence. No step was performed by hand in a spreadsheet.")
    code_block(doc, """R version 4.5.0 (2025-04-11) -- "How About a Twenty-Six"
Platform: x86_64-pc-linux-gnu
Attached: dplyr 1.2.1, ggplot2 4.0.3, tidyr 1.3.2, readr 2.2.0,
          stringr 1.6.0, scales 1.4.0, corrplot 0.95, gridExtra 2.3.1
BLAS / LAPACK: system reference libraries
set.seed(42)   # used only for the Shapiro–Wilk subsample""",
               label="Code / output 3.1 — sessionInfo() (abridged).")
    body(doc,
         "Base-R functions required by the brief (summary(), str(), and the classical plotting "
         "stack) are used for the official diagnostics. Tidyverse verbs are used where they make "
         "grouped panel operations (by-country interpolation, by-status medians) less error-prone "
         "than equivalent split–apply–combine in base R. ggplot2 produces the publication figures; "
         "corrplot produces the correlation heat map; stats::lm, stats::t.test, stats::var.test "
         "and stats::shapiro.test produce the inferential snapshots.")

    # ======================================================================
    # 4. INITIAL INSPECTION
    # ======================================================================
    h1(doc, "4.  Initial inspection with base-R diagnostics")
    body(doc,
         "The brief requires an exploratory pass with summary(), str() and related inspection "
         "tools before any transformation. Figure 2 is a console capture of that first pass. "
         "Three facts are immediately visible and will drive the rest of the week.")
    bullet(doc, "The file is 2,938 × 22. Country is a character vector, Year an integer, Status a character flag, and the remaining 19 fields are numeric.")
    bullet(doc, "Headers are not safe identifiers. Life expectancy, BMI and thinness 1–19 years carry leading or doubled spaces. Any unquoted $ selection of those names will fail silently or throw.")
    bullet(doc, "Afghanistan’s own first eight rows already display the population/GDP unit-mixing problem: population flips from 33.7 million (2015) to 327,582 (2014) to 31.7 million (2013). That is not demography.")

    add_figure(doc, plot_path("ss_01_str.png"),
               "Figure 2. RStudio console capture: read.csv, dim(), names(), str() and the status table.",
               width=6.5)

    code_block(doc, """raw <- read.csv("data/Life_Expectancy_Data.csv",
                check.names = FALSE, stringsAsFactors = FALSE)
dim(raw)                 # 2938  22
str(raw)
summary(raw)
length(unique(raw$Country))
range(raw$Year)
table(raw$Status)""",
               label="Code 4.1 — required first-look functions.")

    body(doc,
         "summary() on the raw frame (full transcript in outputs/01_raw_inspection.txt) already "
         "sketches the shape of the outcome and the scale problems among the covariates. Life "
         "expectancy runs from 36.3 to 89.0 years with ten missing values, a mean of 69.22 and a "
         "median of 72.10 — a left-skewed distribution, as expected when a long lower tail of "
         "high-mortality countries pulls the mean below the median. Adult mortality has a maximum "
         "of 723 per 1,000. Infant deaths reach 1,800 and measles cases 212,183; both are counts "
         "dominated by a handful of large, high-burden countries. GDP per capita ranges from "
         "$1.68 to $119,173. Population ranges from 34 to 1.29 billion. Hepatitis B, Polio and "
         "Diphtheria are nominally percentages but have minima of 1, 3 and 2 — values that may "
         "be genuine coverage failures or truncated two-digit numbers.")

    add_figure(doc, plot_path("ss_02_missing.png"),
               "Figure 3. RStudio console capture: colSums(is.na()), complete-case rate and summary() of the outcome.",
               width=6.5)

    # ======================================================================
    # 5. QUALITY ASSESSMENT
    # ======================================================================
    h1(doc, "5.  Data-quality assessment")
    h2(doc, "5.1  Missingness")
    body(doc,
         "The raw matrix contains 2,563 missing cells, or 3.97 percent of all entries. That "
         "headline figure is misleadingly reassuring. Missingness is concentrated: only 56.1 "
         "percent of rows are complete cases, so a naïve na.omit() would throw away 1,289 "
         "country–years and would systematically drop countries with weaker vital-registration "
         "systems. Table 2 ranks the 14 incomplete fields.")

    add_table(
        doc,
        ["Variable", "N missing", "% missing", "N complete", "Type"],
        [
            ["population", "652", "22.19", "2,286", "numeric"],
            ["hepatitis_b", "553", "18.82", "2,385", "integer"],
            ["gdp", "448", "15.25", "2,490", "numeric"],
            ["total_expenditure", "226", "7.69", "2,712", "numeric"],
            ["alcohol", "194", "6.60", "2,744", "numeric"],
            ["income_composition", "167", "5.68", "2,771", "numeric"],
            ["schooling", "163", "5.55", "2,775", "numeric"],
            ["bmi / thinness_1_19 / thinness_5_9", "34 each", "1.16", "2,904", "numeric"],
            ["polio / diphtheria", "19 each", "0.65", "2,919", "integer"],
            ["life_expectancy / adult_mortality", "10 each", "0.34", "2,928", "numeric"],
        ],
        title="Table 2. Missingness ranked by variable (raw file, n = 2,938).",
    )

    add_figure(doc, plot_path("01_missingness_bars.png"),
               "Figure 4. Percent of rows missing, by variable. Population and Hepatitis B dominate.",
               width=6.3)
    add_figure(doc, plot_path("02_missingness_matrix.png"),
               "Figure 5. Missingness matrix in file order. Vertical red bands are systematically incomplete fields; "
               "horizontal streaks are countries with whole series missing.",
               width=6.3)

    body(doc,
         "The matrix view (Figure 5) is more informative than the bar chart. Population, "
         "Hepatitis B and GDP form wide vertical bands: they are missing in long stretches, not "
         "as isolated cells. That pattern is what a missing-at-random (MAR) mechanism given "
         "country identity looks like, and it is why a within-country interpolation is more "
         "defensible than a global mean. The ten life-expectancy missings sit on the same ten "
         "rows as the ten adult-mortality missings — the micro-states identified in Section 2.4.")

    add_table(
        doc,
        ["Variable never observed for the country", "N countries"],
        [
            ["population", "48"],
            ["gdp", "30"],
            ["income_composition", "17"],
            ["schooling", "13"],
            ["hepatitis_b", "9"],
            ["alcohol", "2"],
            ["total_expenditure", "2"],
        ],
        title="Table 3. Countries for which an entire 16-year series is unobserved.",
    )

    body(doc,
         "Table 3 is the reason a pure interpolation strategy is not enough. Interpolation "
         "cannot invent a Hepatitis B series for a country that never reported one. Those "
         "countries need a between-country donor — here, the median of other countries that "
         "share the same development status.")

    h2(doc, "5.2  Duplicates and keys")
    body(doc,
         "There are zero exact duplicate rows and zero duplicate (country, year) keys. The "
         "file is a proper panel on those two dimensions. Status is constant within country "
         "across years, so it is a country-level attribute stored in long format rather than a "
         "time-varying covariate.")

    add_figure(doc, plot_path("03_status_mix.png"),
               "Figure 6. Mix of country–year observations by development status "
               "(512 Developed, 2,426 Developing in the raw file).",
               width=5.2)

    h2(doc, "5.3  Domain and integrity checks")
    body(doc,
         "Before any imputation, every numeric field was checked against a domain rule. Infant "
         "deaths never exceed under-five deaths (0 violations). Immunization coverages all lie "
         "in [0, 100]. Life expectancy lies in [36.3, 89]. Schooling lies in [0, 20.7]. Income "
         "composition lies in [0, 1]. Alcohol is never negative. Population and GDP are never "
         "non-positive. Two classes of defect survive these bounds and are more serious.")

    h3(doc, "Population and GDP unit-mixing")
    body(doc,
         "A within-country year-to-year ratio greater than 5 or less than 0.2 occurs 1,256 times "
         "for population and 781 times for GDP (threshold 8×). Afghanistan 2015 versus 2014 is "
         "the canonical example (33.7 million versus 327,582). Zimbabwe 2003 versus 2002 repeats "
         "the pattern (12.6 million versus 125,525). These are not wars, famines or currency "
         "collapses; they are the signature of a merge in which some UN figures were stored in "
         "full units and some were truncated or stored in thousands. Treating them as genuine "
         "outliers and winsorising them would smear a data-entry bug across a real series. "
         "Section 6.4 describes a spike-repair rule that targets exactly this pattern.")

    h3(doc, "Implausible BMI and possibly truncated immunization")
    body(doc,
         "BMI falls outside a generous [10, 80] adult-mean window in 287 rows, and the raw "
         "minimum is 1.0. Three hundred and fifty-seven rows have a Polio, Diphtheria or "
         "Hepatitis B value in (0, 10). Afghanistan 2015 reports Polio = 6 beside Diphtheria = 65 "
         "and Hepatitis B = 65; Angola 2009 reports Diphtheria = 6 beside Polio = 63. Recoding "
         "6 → 60 would be a guess. The values are left as published and treated as a limitation.")

    h3(doc, "Status mislabels")
    body(doc,
         "The WHO extract codes Finland and Greece as Developing. That is a known defect of this "
         "public file, not a geopolitical statement. The label is retained as published so that "
         "results remain comparable with other analyses of the same extract; the implication is "
         "that the Developed group is slightly contaminated by high-income countries and the "
         "Developing mean is slightly pulled upward. The contamination is small relative to the "
         "12-year gap documented in Section 7.")

    code_block(doc, """# integrity audit (abridged output)
infant_deaths > under_five_deaths : 0
Polio / HepB / Diphtheria outside [0, 100] : 0 / 0 / 0
BMI outside [10, 80]              : 287
Life expectancy outside [30, 90]  : 0
Population year-to-year jumps     : 1256
GDP year-to-year jumps            : 781
Immunization values in (0, 10)    : 357 rows""",
               label="Output 5.1 — domain checks (outputs/04_integrity.txt).")

    h2(doc, "5.4  Raw descriptive statistics")
    body(doc,
         "Table 4 reports moments on the raw extract, using pairwise complete observations. "
         "Skewness and kurtosis identify the variables that will later need a log transform: "
         "population (skew 15.9, kurtosis 300), infant deaths (9.8 / 119), measles (9.4 / 118), "
         "under-five deaths (9.5 / 112), HIV/AIDS (5.4 / 38), percentage expenditure (4.6 / 30) "
         "and GDP (3.2 / 15). Life expectancy is only mildly left-skewed (−0.64). Schooling is "
         "close to symmetric. Immunization coverages are left-skewed because most countries "
         "cluster near 90–99 percent with a long lower tail of weak programmes.")

    add_table(
        doc,
        ["Variable", "N", "Mean", "SD", "Min", "Median", "Max", "Skew"],
        [
            ["life_expectancy", "2,928", "69.23", "9.52", "36.3", "72.1", "89.0", "−0.64"],
            ["adult_mortality", "2,928", "164.8", "124.3", "1", "144", "723", "1.17"],
            ["infant_deaths", "2,938", "30.3", "117.9", "0", "3", "1,800", "9.78"],
            ["alcohol", "2,744", "4.60", "4.05", "0.01", "3.76", "17.87", "0.59"],
            ["hepatitis_b", "2,385", "80.94", "25.07", "1", "92", "99", "−1.93"],
            ["measles", "2,938", "2,420", "11,467", "0", "17", "212,183", "9.43"],
            ["bmi", "2,904", "38.32", "20.04", "1.0", "43.5", "87.3", "−0.22"],
            ["polio", "2,919", "82.55", "23.43", "3", "93", "99", "−2.10"],
            ["hiv_aids", "2,938", "1.74", "5.08", "0.1", "0.1", "50.6", "5.39"],
            ["gdp", "2,490", "7,483", "14,270", "1.7", "1,767", "119,173", "3.20"],
            ["population", "2,286", "1.28e7", "6.10e7", "34", "1.39e6", "1.29e9", "15.90"],
            ["income_composition", "2,771", "0.628", "0.211", "0.00", "0.677", "0.948", "−1.14"],
            ["schooling", "2,775", "11.99", "3.36", "0.0", "12.3", "20.7", "−0.60"],
        ],
        title="Table 4. Descriptive statistics on the raw extract (pairwise complete).",
    )

    add_table(
        doc,
        ["Status", "N", "Mean", "SD", "Min", "Q1", "Median", "Q3", "Max"],
        [
            ["Developing", "2,416", "67.11", "9.01", "36.3", "61.1", "69.00", "74.0", "89"],
            ["Developed", "512", "79.20", "3.93", "69.9", "76.8", "79.25", "81.7", "89"],
        ],
        title="Table 5. Life expectancy by development status on the raw extract.",
    )
    body(doc,
         "Two features of Table 5 will recur. First, the raw gap is 12.09 years. Second, the "
         "developing-country standard deviation is more than twice the developed-country "
         "standard deviation (9.01 versus 3.93). Developed countries are a tight club near 80; "
         "developing countries span the entire support of the outcome. Any later test that "
         "assumes equal variances is therefore inappropriate — hence the Welch t-test in "
         "Section 7.6.")

    # ======================================================================
    # 6. CLEANING METHODOLOGY
    # ======================================================================
    h1(doc, "6.  Cleaning methodology")
    h2(doc, "6.1  Guiding principles")
    body(doc,
         "Cleaning is not a sequence of default function calls. Each destructive step is "
         "justified by a missingness mechanism or a domain rule. The principles used here are:")
    bullet(doc, "Do not drop a row unless the outcome is unusable. Complete-case analysis on this file is a 44 percent sample-size loss and a selection on statistical capacity.")
    bullet(doc, "Respect the panel. A country’s own recent past is a better donor than the global mean. Interpolation is therefore the first imputer; a status-group median is the fallback for never-observed series.")
    bullet(doc, "Do not “fix” scientifically meaningful extremes. Sierra Leone’s life expectancy near 40, Botswana’s HIV mortality, and India’s infant-death counts are the signal, not the noise.")
    bullet(doc, "Do fix merge artefacts. A 100-fold population jump between adjacent years is not a vital event.")
    bullet(doc, "Keep a paper trail. Missingness flags for the three most incomplete fields travel with the cleaned file so that a later model can test whether “was missing” still predicts the outcome after imputation (a simple MNAR check).")
    bullet(doc, "Separate analysis-scale from reporting-scale. Z-scores and log1p transforms are stored as additional columns; the original units are never overwritten, so every figure in Section 7 can be read in years, dollars and percentages.")

    add_table(
        doc,
        ["Step", "Action", "Rows", "Columns", "Missing cells (core)"],
        [
            ["0", "Import raw CSV", "2,938", "22", "2,563"],
            ["1", "Standardise names; factor status", "2,938", "22", "2,563"],
            ["2", "Drop 10 outcome-missing rows", "2,928", "22", "2,543*"],
            ["3", "Add 3 missingness flags", "2,928", "25", "2,543*"],
            ["4", "Within-country interpolation", "2,928", "25", "1,680"],
            ["5", "Status-median + global-median fill", "2,928", "25", "0"],
            ["6", "Winsorise 6 fields; spike-repair pop/GDP", "2,928", "25", "0"],
            ["7", "log1p, z-score, min-max, dummy, year_c", "2,928", "59", "0"],
        ],
        title="Table 6. Cleaning log. *Approximate: outcome-NA rows also carried covariate NAs. "
              "“Core” means the original 19 numeric fields.",
    )

    h2(doc, "6.2  Column standardisation")
    body(doc,
         "Raw headers were passed through stringr::str_squish() and then mapped onto a fixed "
         "snake_case vocabulary (Table 1). Status was stored as a factor with the reference "
         "level Developing, so that the later dummy status_developed reads in the natural "
         "direction. Country names were squished to remove accidental padding. Year was forced "
         "to integer. This step changes no values; it only makes the frame programmable.")
    code_block(doc, """names(raw) <- stringr::str_squish(names(raw))
names(raw) <- unname(name_map[names(raw)])   # see Appendix A
df$status  <- factor(df$status, levels = c("Developing", "Developed"))
df$year    <- as.integer(df$year)
df$country <- stringr::str_squish(df$country)""",
               label="Code 6.1 — name and type standardisation.")

    h2(doc, "6.3  Missing-value treatment")
    body(doc,
         "Rubin’s taxonomy is the organising frame (Rubin, 1976). The ten missing life-expectancy "
         "values are missing because the entity was never in the WHO mortality database — closer "
         "to missing not at random (MNAR) than to coin-flip MCAR, and in any case unusable as an "
         "outcome. They are dropped. The remaining missingness is treated as missing at random "
         "(MAR) given country identity and development status: once we know which country and "
         "whether it is coded Developed, the fact of a hole is assumed not to depend on the "
         "unseen value. That is an assumption, not a theorem; the missingness flags exist so "
         "that it can be relaxed later.")

    add_figure(doc, plot_path("missing_decision_tree.png"),
               "Figure 7. Decision tree applied independently to every numeric covariate.",
               width=6.5)

    h3(doc, "Step A — drop unusable outcomes")
    body(doc,
         "Ten rows, ten countries, one year each (2013), no life expectancy, no adult mortality. "
         "Keeping them would force every subsequent mean, correlation and model to decide what "
         "to do with an undefined outcome. They are removed. The analysis sample is then a "
         "balanced 183 × 16 panel of 2,928 rows.")

    h3(doc, "Step B — within-country linear interpolation")
    body(doc,
         "For each numeric covariate and each country, observed (year, value) pairs are "
         "connected with a straight line and extrapolated as a constant to the ends of the "
         "2000–2015 window (stats::approx with rule = 2). A country with a single observed "
         "year donates that constant to the other fifteen. A country with no observed year is "
         "left untouched and falls through to Step C. This step is the right tool for Alcohol "
         "in 2015 (a one-year reporting lag: 177 of the 194 Alcohol holes are in 2015) and for "
         "occasional one- or two-year gaps in immunization and expenditure.")
    code_block(doc, """interp_one <- function(x, yr) {
  ok <- !is.na(x)
  if (sum(ok) == 0) return(x)
  if (sum(ok) == 1) return(rep(x[ok][1], length(x)))
  approx(x = yr[ok], y = x[ok], xout = yr, rule = 2)$y
}
df <- df %>%
  arrange(country, year) %>%
  group_by(country) %>%
  mutate(across(all_of(impute_cols), ~ interp_one(.x, year))) %>%
  ungroup()""",
               label="Code 6.2 — panel interpolation.")

    body(doc,
         "After interpolation, 1,680 missing cells remain. They are exactly the country–variable "
         "blocks listed in Table 3: series that interpolation cannot touch because they were "
         "never observed.")

    h3(doc, "Step C — status-specific median")
    body(doc,
         "Each remaining hole is filled with the median of the same variable among other "
         "countries that share the donor row’s development status. Conditioning on status is "
         "the transparent MAR assumption: a never-reporting Developing country is more like "
         "other Developing countries than like the global pool, which is pulled upward by "
         "high-income states. After this step the numeric analysis matrix has zero missing "
         "cells; the global-median safety net (Step D) is not required on this file.")

    h3(doc, "Step E — missingness flags")
    body(doc,
         "Three binary indicators — flag_pop_missing, flag_hep_missing, flag_gdp_missing — "
         "record whether the original cell was empty. Their prevalences in the analysis sample "
         "are 22.0 percent, 18.9 percent and 15.1 percent. They are not used in the Week 1 "
         "EDA, but they travel with the cleaned CSV so that a Week 2 model can test, for "
         "example, whether “population was imputed” still predicts life expectancy after the "
         "imputed population is in the equation.")

    add_figure(doc, plot_path("ss_03_impute.png"),
               "Figure 8. RStudio console capture confirming the 2,938 → 2,928 cut and a fully completed numeric matrix.",
               width=6.5)
    add_figure(doc, plot_path("04_imputation_density.png"),
               "Figure 9. Observed-only densities versus the completed sample for the five most-imputed fields. "
               "The completed densities are slightly less extreme in the tails, as expected when status medians "
               "fill never-observed series, but the shapes are not rewritten.",
               width=6.4)

    callout(
        doc,
        "Why not multiple imputation?",
        "A fully Bayesian or chained-equation multiple imputation (mice, Amelia) would be the "
        "right tool for a confirmatory model that needed valid standard errors. It is the wrong "
        "tool for a Week 1 cleaning report: it is opaque to an examiner, it produces several "
        "completed frames rather than one deliverable CSV, and the dominant holes here are "
        "whole-country series for which the MAR donor is already explicit. Single, documented, "
        "panel-aware imputation is the honest choice at this stage."
    )

    h2(doc, "6.4  Outlier detection and treatment")
    body(doc,
         "Two classical rules were applied to the imputed analysis sample: Tukey’s inner fences "
         "(Q1 − 1.5·IQR, Q3 + 1.5·IQR) and the |z| > 3 rule (Tukey, 1977). They are audits, not "
         "deletion rules. Table 7 shows why deletion would be disastrous. Eighteen percent of "
         "measles values and 15 percent of GDP values fall outside the Tukey fences, because "
         "both series are genuinely heavy-tailed. “Outlier” here mostly means “India, China, "
         "Nigeria, or a high-income oil state”, not “a bad cell”.")

    add_table(
        doc,
        ["Variable", "N IQR", "% IQR", "N |z|>3", "% |z|>3", "Skew", "Action"],
        [
            ["life_expectancy", "10", "0.34", "2", "0.07", "−0.64", "Keep — real low tail"],
            ["adult_mortality", "82", "2.80", "40", "1.37", "1.17", "Keep — HIV-era peaks"],
            ["infant_deaths", "315", "10.76", "37", "1.26", "9.76", "Keep + log1p"],
            ["alcohol", "0", "0.00", "3", "0.10", "0.61", "Winsor 1/99"],
            ["percentage_expenditure", "388", "13.25", "84", "2.87", "4.64", "Keep + log1p"],
            ["hepatitis_b", "311", "10.62", "0", "0.00", "−1.48", "Keep (bounded %)"],
            ["measles", "542", "18.51", "48", "1.64", "9.42", "Keep + log1p"],
            ["bmi", "0", "0.00", "0", "0.00", "−0.23", "Winsor 1/99"],
            ["under_five_deaths", "394", "13.46", "34", "1.16", "9.47", "Keep + log1p"],
            ["polio", "259", "8.85", "177", "6.05", "−2.06", "Keep (bounded %)"],
            ["hiv_aids", "542", "18.51", "68", "2.32", "5.38", "Keep + log1p"],
            ["gdp", "459", "15.68", "91", "3.11", "3.46", "Spike-repair + log1p"],
            ["population", "452", "15.44", "24", "0.82", "17.92", "Spike-repair + log1p"],
            ["thinness_1_19", "100", "3.42", "54", "1.84", "1.72", "Winsor 1/99"],
            ["income_composition", "130", "4.44", "130", "4.44", "−1.17", "Winsor 1/99"],
            ["schooling", "59", "2.02", "26", "0.89", "−0.60", "Keep"],
        ],
        title="Table 7. Outlier audit on the imputed analysis sample (n = 2,928) and the action taken.",
    )

    body(doc,
         "Six moderately tailed continuous covariates — bmi, alcohol, total_expenditure, "
         "thinness_1_19, thinness_5_9, income_composition — are winsorised at the 1st and 99th "
         "percentiles. Winsorising (replacing the tail with the percentile itself) is preferred "
         "to deletion because it retains the row and merely damps leverage. Life expectancy, "
         "adult mortality, HIV/AIDS and schooling are not winsorised: their extremes are the "
         "scientific object. Count and size variables are not winsorised; they are logged.")

    h3(doc, "Spike repair for population and GDP")
    body(doc,
         "A point whose natural logarithm differs from both of its within-country neighbours by "
         "more than log(5) is replaced by that country’s median. The rule is deliberately local. "
         "A country that is genuinely large in every year (China, India) is untouched, because "
         "no year is a spike relative to its neighbours. A year that is 100 times smaller than "
         "both neighbours is exactly the unit-mixing bug, and it is the year that is replaced. "
         "Genuine growth of 3–6 percent a year is far inside the threshold.")
    code_block(doc, """winsor01 <- function(x) {
  qs <- quantile(x, c(0.01, 0.99), names = FALSE)
  pmin(pmax(x, qs[1]), qs[2])
}
repair_spikes <- function(x, thresh = log(5)) {
  n <- length(x); if (n < 3) return(x)
  lx <- log(pmax(x, 1e-9)); out <- x; med <- median(x)
  for (i in seq_len(n)) {
    neigh <- c(if (i > 1) lx[i - 1], if (i < n) lx[i + 1])
    if (all(abs(lx[i] - neigh) > thresh)) out[i] <- med
  }
  out
}""",
               label="Code 6.3 — winsorisation and within-country spike repair.")

    add_figure(doc, plot_path("05_boxplots_by_status.png"),
               "Figure 10. Post-cleaning boxplots of eight core variables by development status. "
               "Note the compressed developed-country boxes for life expectancy and adult mortality, "
               "and the long developing-country HIV tail.",
               width=6.5)
    add_figure(doc, plot_path("06_le_violin.png"),
               "Figure 11. Life-expectancy violin and box plot by status on the analysis sample. "
               "The developing distribution is left-skewed and more than twice as dispersed.",
               width=5.6)

    h2(doc, "6.5  Transformations and normalisation")
    body(doc,
         "Three complementary scalings are stored side by side. None overwrites the raw units.")
    bullet(doc, "log1p(x) = log(1 + x) for the seven right-skewed size, count and money fields: gdp, population, measles, infant_deaths, under_five_deaths, percentage_expenditure, hiv_aids. The +1 handles legitimate zeros (a country with no reported measles). After the log, the Preston relationship in Section 7.4 is visually linear on a log-GDP axis.")
    bullet(doc, "Z-score standardisation, (x − x̄) / s, of 19 continuous fields including the log transforms. Every z-column was verified to have mean 0 and standard deviation 1 to machine precision. Z-scores are the default modelling scale: they put schooling (years) and log-GDP (log dollars) on a common footing without claiming that a one-year change equals a one-dollar change.")
    bullet(doc, "Min-max rescaling to [0, 1] of five illustration fields (life_expectancy, adult_mortality, schooling, bmi, alcohol). Min-max is shown because the brief asks for normalisation; it is not the recommended modelling scale here, because a single new extreme in a later year would shift every historical value.")
    code_block(doc, """df <- df %>%
  mutate(across(all_of(log_vars), ~ log1p(.x), .names = "log_{.col}")) %>%
  mutate(across(all_of(z_vars),   ~ as.numeric(scale(.x)), .names = "z_{.col}")) %>%
  mutate(across(all_of(mm_src),   minmax, .names = "mm_{.col}"))
# Verification: every z_* column has mean ≈ 0 and sd ≈ 1 (see Output 6.1).""",
               label="Code 6.4 — log1p, z-score and min-max columns.")

    add_figure(doc, plot_path("07_normalization.png"),
               "Figure 12. Schooling is already well-behaved; GDP is not. A log1p followed by a z-score "
               "turns a 100,000-dollar tail into a symmetric modelling feature. Min-max merely compresses "
               "the same skew into [0, 1].",
               width=6.5)

    h2(doc, "6.6  Encoding of categorical variables")
    body(doc,
         "Status is encoded as a single dummy, status_developed = 1 if Developed and 0 otherwise. "
         "The dummy is a bijection of a two-level factor, so no information is lost and no dummy "
         "trap is created. The original factor is retained for grouped plots and for the Welch "
         "tests. Country is retained as a character identifier and as a 183-level factor "
         "(country_f). It is deliberately not one-hot encoded. A 182-column sparse block would "
         "be useless for EDA, would make every correlation matrix unreadable, and would leak "
         "country identity into any later predictive model that was supposed to generalise "
         "across countries. Year is kept as an integer and is also stored as a centred trend, "
         "year_c = year − 2007.5, so that an intercept in a later model is the mid-sample year "
         "rather than the meaningless year 0.")

    add_table(
        doc,
        ["Construct", "Rule", "N columns created"],
        [
            ["status_developed", "1 if status == Developed", "1"],
            ["country_f", "factor(country), identifier only", "1"],
            ["year_c", "year − 2007.5", "1"],
            ["log_*", "log1p of 7 skewed fields", "7"],
            ["z_*", "scale() of 19 continuous fields", "19"],
            ["mm_*", "min-max of 5 illustration fields", "5"],
            ["flag_*_missing", "1 if original cell was NA", "3"],
        ],
        title="Table 8. Encoding and transform inventory. The cleaned file has 59 columns.",
    )
    code_block(doc, """df <- df %>% mutate(
  status_developed = as.integer(status == "Developed"),
  country_f        = factor(country),
  year_c           = year - 2007.5
)
table(df$status, df$status_developed)
#             0    1
# Developing 2416    0
# Developed     0  512""",
               label="Code / output 6.5 — dummy encoding check.")

    callout(
        doc,
        "Cleaned deliverable.",
        "write.csv(df, \"data/life_expectancy_cleaned.csv\") produces a 2,928 × 59 modelling-ready "
        "frame with zero missing cells among the original numeric fields, retained original units, "
        "analysis-scale transforms, three missingness flags and a documented dummy. That file, not "
        "the raw extract, is the input to Section 7."
    )

    # ======================================================================
    # 7. EDA
    # ======================================================================
    h1(doc, "7.  Exploratory analysis")
    body(doc,
         "The cleaned sample has mean life expectancy 69.22 years (SD 9.52), minimum 36.3 and "
         "maximum 89.0. The developed mean is 79.20 (SD 3.93) on 512 country–years; the "
         "developing mean is 67.11 (SD 9.01) on 2,416 country–years. The gap is 12.09 years.")

    h2(doc, "7.1  Univariate structure of life expectancy")
    add_figure(doc, plot_path("08_le_histogram.png"),
               "Figure 13. Life-expectancy density by status. Developed countries form a tight mass "
               "between 75 and 85 years. Developing countries are left-skewed, with a long tail into the 40s.",
               width=6.3)
    body(doc,
         "Figure 13 is the single most important univariate picture in the file. It is a mixture, "
         "not a unimodal normal. A Shapiro–Wilk test on a 2,000-row subsample rejects normality "
         "at any conventional level (W = 0.956, p < 2.2 × 10⁻¹⁶). That is not a reason to abandon "
         "linear models — with n = 2,928 the central limit theorem is doing the work that "
         "normality of the raw outcome does not — but it is a reason to report medians alongside "
         "means, to use Welch rather than Student, and to look at residuals rather than assume "
         "them. The developing-country left tail is the HIV-era southern-African and conflict-"
         "affected observations that Section 7.4 will reconnect to the hiv_aids field.")

    h2(doc, "7.2  Time trends")
    add_figure(doc, plot_path("09_le_trend.png"),
               "Figure 14. Annual mean life expectancy with 95% confidence bands of the mean, 2000–2015.",
               width=6.4)

    add_table(
        doc,
        ["Year", "N", "Global mean", "Developing", "Developed", "Gap"],
        [
            ["2000", "183", "66.75", "64.62", "76.80", "12.18"],
            ["2003", "183", "67.43", "65.21", "77.94", "12.73"],
            ["2006", "183", "68.67", "66.45", "79.13", "12.68"],
            ["2009", "183", "69.94", "67.89", "79.58", "11.69"],
            ["2012", "183", "70.92", "68.90", "80.44", "11.55"],
            ["2015", "183", "71.62", "69.69", "80.71", "11.02"],
            ["Change 2000–15", "—", "+4.87", "+5.07", "+3.91", "−1.16"],
        ],
        title="Table 9. Selected annual means (full series in Appendix B). Gap = Developed − Developing.",
    )
    body(doc,
         "Three trend facts are robust. Global mean life expectancy rose by 4.87 years between "
         "2000 and 2015. Developing countries gained more than developed countries (+5.07 versus "
         "+3.91), so the gap narrowed by about 1.2 years, from 12.18 to 11.02. The developed "
         "series is not monotone — it dips in 2008 and again in 2012 — which is consistent with "
         "a small-N group (32 countries) rather than with a genuine reversal of the secular "
         "gain. The developing series is almost monotone and steepens after 2005, the period in "
         "which antiretroviral therapy scaled in southern Africa and under-five mortality fell "
         "under the Millennium Development Goals.")

    h2(doc, "7.3  Correlation structure")
    body(doc,
         "Figure 15 is the Pearson matrix on the cleaned sample. Figure 16 ranks every covariate "
         "by its correlation with life expectancy. Four blocks dominate the matrix and should "
         "constrain any later model.")

    add_figure(doc, plot_path("10_correlation_heatmap.png"),
               "Figure 15. Upper-triangle Pearson correlation matrix on the cleaned analysis sample.",
               width=6.4)
    add_figure(doc, plot_path("11_le_correlations.png"),
               "Figure 16. Covariates ranked by Pearson r with life expectancy.",
               width=6.2)

    add_table(
        doc,
        ["Variable", "r with life expectancy", "Direction"],
        [
            ["schooling", "+0.732", "Positive — strongest"],
            ["income_composition", "+0.703", "Positive (HDI income index)"],
            ["adult_mortality", "−0.696", "Negative — strongest"],
            ["bmi", "+0.566", "Positive (see quality caveat)"],
            ["hiv_aids", "−0.557", "Negative"],
            ["gdp", "+0.498", "Positive (raw dollars)"],
            ["thinness_1_19", "−0.490", "Negative"],
            ["diphtheria", "+0.475", "Positive"],
            ["polio", "+0.460", "Positive"],
            ["alcohol", "+0.406", "Positive — confounded by status"],
            ["percentage_expenditure", "+0.382", "Positive"],
            ["hepatitis_b", "+0.339", "Positive"],
            ["total_expenditure", "+0.232", "Positive, modest"],
            ["under_five_deaths", "−0.223", "Negative"],
            ["infant_deaths", "−0.197", "Negative"],
            ["measles", "−0.158", "Negative"],
            ["population", "−0.027", "Essentially zero"],
        ],
        title="Table 10. Pearson correlations with life expectancy (cleaned sample).",
    )

    body(doc,
         "The four structural blocks are as follows. First, the human-development block: "
         "schooling and income composition correlate at 0.80 with each other and at 0.73 / 0.70 "
         "with life expectancy. They are two faces of the same UNDP construct and should not "
         "both enter a later model without regularisation or a principal component. Second, the "
         "mortality block: adult mortality (r = −0.70) and HIV/AIDS (r = −0.56) are the dominant "
         "negative correlates; infant and under-five deaths are weaker because they are counts, "
         "not rates, and are dominated by a few large countries. Third, the immunization block: "
         "polio and diphtheria correlate at 0.68 with each other and at about 0.46–0.47 with "
         "life expectancy; hepatitis B is a looser member of the same family. Fourth, the "
         "redundancy block: infant_deaths and under_five_deaths correlate at 1.00 in this extract "
         "(they are nearly deterministic transforms of each other), and the two thinness series "
         "correlate at 0.94. A later model that included both members of either pair would be "
         "numerically unstable and scientifically redundant.")
    body(doc,
         "Two correlations need a verbal warning. Alcohol’s positive association with life "
         "expectancy (r = 0.41) is not a licence to drink; it is a confounding of development "
         "status (richer countries drink more recorded alcohol and live longer). Population’s "
         "near-zero correlation (r = −0.03) is a reminder that national size is not a health "
         "determinant once the unit is the country–year rather than the person.")

    h2(doc, "7.4  Key bivariate relationships")
    h3(doc, "Schooling")
    add_figure(doc, plot_path("12_schooling_scatter.png"),
               "Figure 17. Mean years of schooling versus life expectancy, with status-specific OLS fits.",
               width=6.3)
    body(doc,
         "The schooling slope is steep in both groups and is one of the most stable pictures in "
         "the social epidemiology of longevity. The developed-country cloud sits further up and "
         "to the right but is not a different relationship; it is the same line, observed over a "
         "narrower, higher range. A one-year increase in mean schooling is associated, in the "
         "unconditional scatter, with well over half a year of additional life; the conditional "
         "OLS in Section 7.6 will put the partial association at +0.98 years.")

    h3(doc, "The Preston curve")
    add_figure(doc, plot_path("13_gdp_preston.png"),
               "Figure 18. The Preston curve in this extract: life expectancy against log10 GDP per capita, "
               "with a LOESS smoother. Gains flatten above roughly $10,000.",
               width=6.3)
    body(doc,
         "Preston (1975) documented that the cross-national relationship between income and life "
         "expectancy is concave: a given increment of GDP buys many years at low income and "
         "almost none at high income. Figure 18 is that curve in the 2000–2015 extract. The "
         "developed-country points occupy the flat upper limb; the developing-country points "
         "occupy the steep lower limb. A linear model in raw dollars would be a misspecification; "
         "a linear model in log GDP is a first-order approximation to the Preston curve, which "
         "is why log_gdp rather than gdp enters the OLS snapshot.")

    h3(doc, "Adult mortality and HIV/AIDS")
    add_figure(doc, plot_path("14_adult_mortality_scatter.png"),
               "Figure 19. Adult mortality (probability of dying between 15 and 60, per 1,000) versus life expectancy.",
               width=6.3)
    add_figure(doc, plot_path("15_hiv_scatter.png"),
               "Figure 20. HIV/AIDS deaths per 1,000 live births (log1p axis) versus life expectancy. "
               "The upper tail is almost entirely developing-country observations.",
               width=6.3)
    body(doc,
         "Adult mortality is close to a definitional inverse of life expectancy, and the scatter "
         "in Figure 19 is accordingly tight. It is still worth keeping in a multivariable model "
         "because it concentrates the working-age component of mortality and leaves the infant "
         "and child component to the under-five series. HIV/AIDS (Figure 20) is the epidemic "
         "that produced the left tail of Figure 13. Values above 10 deaths per 1,000 live births "
         "are confined to developing countries and sit at life expectancies of 40–55 years. Any "
         "narrative of the 2000–2015 gain that does not mention antiretroviral scale-up is "
         "incomplete.")

    h3(doc, "BMI — a quality warning in picture form")
    add_figure(doc, plot_path("16_bmi_scatter.png"),
               "Figure 21. Published BMI versus life expectancy. The cluster of values above 50 and the "
               "mass near 5–15 are not credible national adult means.",
               width=6.3)
    body(doc,
         "Figure 21 is included as a negative result. The published BMI field produces a "
         "respectable-looking positive correlation (r = 0.57) that should not be trusted. "
         "National adult mean BMI does not take values of 5 or of 70. The field is either a "
         "mixture of child and adult series or a coding error, and the correlation with life "
         "expectancy is therefore partly a correlation with whatever data-quality process "
         "produced those values. BMI is retained in the cleaned file and even enters the OLS "
         "snapshot so that the coefficient can be seen and discounted; it should not be used as "
         "a clean anthropometric covariate in later weeks without an external repair.")

    h3(doc, "Immunization and thinness")
    add_figure(doc, plot_path("18_immunization.png"),
               "Figure 22. Densities of Hepatitis B, Polio and Diphtheria coverage by status. "
               "Developed countries pile up against the 95–99 percent ceiling; developing countries "
               "have a long lower tail.",
               width=6.4)
    add_figure(doc, plot_path("19_thinness_hdi.png"),
               "Figure 23. Prevalence of thinness at ages 1–19 versus the UNDP income-composition index.",
               width=6.3)
    body(doc,
         "Immunization coverages are ceiling-censored: once a country reaches the high 90s there "
         "is nowhere to go, which is why the developed densities in Figure 22 are so tight. "
         "Thinness falls linearly as the HDI income index rises (Figure 23). Both pictures are "
         "consistent with a single latent construct — state capacity and living standards — "
         "expressing itself through several measured channels.")

    h2(doc, "7.5  Country rankings")
    add_figure(doc, plot_path("17_country_rankings.png"),
               "Figure 22. Highest and lowest mean life expectancy over 2011–2015.",
               width=6.4)
    add_table(
        doc,
        ["Highest 2011–15", "Status", "Mean LE", "Lowest 2011–15", "Status", "Mean LE"],
        [
            ["Germany", "Developed", "85.4", "Sierra Leone", "Developing", "50.3"],
            ["Finland*", "Developing*", "84.8", "Chad", "Developing", "52.3"],
            ["Greece*", "Developing*", "84.8", "Côte d'Ivoire", "Developing", "52.4"],
            ["Belgium", "Developed", "84.6", "Angola", "Developing", "52.4"],
            ["Slovenia", "Developed", "84.4", "Lesotho", "Developing", "52.5"],
            ["United Kingdom", "Developed", "84.2", "Central African Rep.", "Developing", "52.6"],
            ["Portugal", "Developed", "84.2", "Nigeria", "Developing", "53.3"],
            ["Austria", "Developed", "84.0", "Somalia", "Developing", "53.9"],
            ["Japan", "Developed", "83.3", "Mozambique", "Developing", "55.7"],
            ["Switzerland", "Developed", "83.0", "South Sudan", "Developing", "56.3"],
        ],
        title="Table 11. Highest and lowest national means, 2011–2015. "
              "*Finland and Greece are mislabelled Developing in this extract (Section 5.3).",
    )
    body(doc,
         "The recent-period ranking is geographically stark. The top ten are Western and "
         "Southern European plus Japan. The bottom ten are West, Central and Southern African, "
         "with Sierra Leone (50.3 years) 35 years behind Germany (85.4). Lesotho’s presence on "
         "the bottom list, despite being a small middle-income country, is the HIV epidemic in "
         "one number. These ranks are means of five years; they are not sensitive to a single "
         "noisy observation.")

    h2(doc, "7.6  Preliminary inference")
    body(doc,
         "The inferential snapshots below are descriptive devices, not a causal model. They "
         "answer two preliminary questions. Is the 12-year status gap a sampling fluctuation? "
         "And, once schooling, income, adult mortality, HIV and BMI are held constant, how much "
         "of the gap remains?")

    add_figure(doc, plot_path("ss_04_inference.png"),
               "Figure 25. RStudio console capture of the Welch t-test and the OLS snapshot.",
               width=6.5)

    h3(doc, "Welch tests")
    body(doc,
         "A Welch two-sample t-test on life expectancy by status rejects equality of means at "
         "any conceivable significance level: t = −47.87, df ≈ 1,807, p < 2.2 × 10⁻¹⁶, 95% CI "
         "for the developing-minus-developed difference [−12.58, −11.59]. The same test on "
         "schooling gives a 4.59-year gap (11.25 versus 15.84, t = −47.95). The same test on "
         "adult mortality gives a 103-point gap (182.8 versus 79.7 per 1,000, t = 30.75). An F "
         "test of the life-expectancy variances rejects equality just as firmly (F = 5.25, "
         "p < 2.2 × 10⁻¹⁶): developing-country life expectancy is five times as variable. Equal-"
         "variance t-tests and pooled residual assumptions are not appropriate on this file.")

    h3(doc, "An interpretive OLS")
    body(doc,
         "The linear model life_expectancy ~ schooling + log_gdp + adult_mortality + hiv_aids + "
         "bmi + status_developed + year_c is fitted by ordinary least squares on the 2,928-row "
         "cleaned sample. It is an accounting identity of associations, not a structural "
         "equation. Reverse causality (health raises GDP), country-level clustering, and omitted "
         "regional effects are all present. With those caveats, the fit is informative.")

    add_table(
        doc,
        ["Term", "Estimate", "Std. error", "t", "p"],
        [
            ["Intercept", "50.113", "0.562", "89.19", "< 2e-16"],
            ["schooling (years)", "0.983", "0.037", "26.56", "< 2e-16"],
            ["log_gdp", "1.213", "0.073", "16.63", "< 2e-16"],
            ["adult_mortality (per 1,000)", "−0.0200", "0.00084", "−23.72", "< 2e-16"],
            ["hiv_aids (per 1,000 births)", "−0.507", "0.019", "−27.25", "< 2e-16"],
            ["bmi (published units)", "0.049", "0.005", "9.89", "< 2e-16"],
            ["status_developed", "0.961", "0.260", "3.69", "0.00023"],
            ["year_c (years from 2007.5)", "0.017", "0.018", "0.97", "0.334"],
        ],
        title="Table 12. OLS snapshot. Residual SE = 4.31 on 2,920 df. R² = 0.796, adjusted R² = 0.795. "
              "F = 1,623 on 7 and 2,920 df.",
    )
    add_figure(doc, plot_path("20_ols_diagnostics.png"),
               "Figure 26. Base-R residual diagnostics for the OLS snapshot. Residuals are roughly "
               "symmetric; a handful of high-leverage low-LE observations appear in the residuals-versus-"
               "leverage panel, as expected from the southern-African tail.",
               width=6.2)
    add_figure(doc, plot_path("21_ols_coefficients.png"),
               "Figure 27. OLS coefficients with 95% confidence intervals (intercept omitted).",
               width=6.0)

    body(doc,
         "Reading the coefficients in original units: an additional year of schooling is "
         "associated with +0.98 years of life expectancy after the other six covariates are "
         "held constant. A one-unit increase in log GDP (a factor of e ≈ 2.72 in dollar GDP per "
         "capita) is associated with +1.21 years. Ten additional adult deaths per 1,000 are "
         "associated with −0.20 years. One additional HIV/AIDS death per 1,000 live births is "
         "associated with −0.51 years. The residual developed-country premium, after schooling, "
         "income and mortality are controlled, is +0.96 years — statistically significant, "
         "substantively modest, and a reminder that most of the raw 12-year gap is accounted "
         "for by the covariates rather than by the label itself. The centred year trend is not "
         "significant (p = 0.33): once the composition of schooling, income and mortality is "
         "held constant, there is little residual secular drift. That is consistent with the "
         "view that the 2000–2015 gain operated through those channels (education expansion, "
         "income growth, antiretroviral therapy) rather than as a mysterious time effect.")
    body(doc,
         "The model explains 79.6 percent of the variance in life expectancy. For a seven-"
         "parameter linear fit on a noisy international panel that is a strong descriptive "
         "performance and a warning: any later machine-learning model that claims a large "
         "improvement on this R² should be asked what it is fitting that schooling, log income, "
         "adult mortality and HIV are not already capturing.")

    # ======================================================================
    # 8. INSIGHTS
    # ======================================================================
    h1(doc, "8.  Initial insights and implications")
    body(doc,
         "The week’s work supports ten statements. Each is a property of the cleaned 2000–2015 "
         "panel, not a universal law.")
    bullet(doc, "Life expectancy is a mixture of two regimes. Developed countries live near 80 with a standard deviation of four years. Developing countries average 67 with a standard deviation of nine and a tail into the 30s and 40s.")
    bullet(doc, "The raw gap is 12.1 years (95% CI 11.6 to 12.6) and is not a sampling artefact. Most of it is accounted for by schooling, income and working-age mortality; a residual premium of about one year remains on the Developed dummy.")
    bullet(doc, "The world got better between 2000 and 2015. The global mean rose 4.9 years, the developing mean rose 5.1, and the gap narrowed by 1.2 years.")
    bullet(doc, "Schooling is the strongest positive correlate (r = 0.73) and retains a near one-for-one partial association in the OLS (+0.98 years of life per year of school).")
    bullet(doc, "The income–longevity relationship is a Preston curve, not a straight line. Log GDP is the right scale; raw GDP is not.")
    bullet(doc, "HIV/AIDS is the dominant epidemic signature in the lower tail. It is almost absent from the developed subsample and is associated with −0.51 years of life per additional death per 1,000 births.")
    bullet(doc, "Several published fields are redundant. Infant and under-five deaths are essentially the same variable (r ≈ 1.00). The two thinness series are nearly so (r ≈ 0.94). Schooling and income composition share r = 0.80. A later model should pick one member of each pair.")
    bullet(doc, "Alcohol’s positive correlation with longevity is confounding, not a dose–response. Population size is irrelevant at the country–year grain.")
    bullet(doc, "The BMI field, the population field and the GDP field are damaged in the public extract. Cleaning can repair the obvious spikes and damp the worst tails; it cannot reconstruct a credible national BMI series from this file alone.")
    bullet(doc, "Complete-case analysis would have been the wrong missing-value strategy. It would have discarded 44 percent of rows and selected on statistical capacity. Panel interpolation plus a status-median fallback retains the rectangle and documents every fill.")

    h2(doc, "8.1  Implications for later modelling weeks")
    body(doc,
         "If a subsequent week asks for a predictive model of life expectancy, the cleaned file "
         "already contains the features that such a model should start from: z_schooling, "
         "z_log_gdp, z_adult_mortality, z_log_hiv_aids, status_developed, year_c, and one "
         "immunization z-score (not three). It should not start from raw GDP, from both infant "
         "and under-five deaths, or from BMI without an external repair. It should cluster "
         "standard errors by country or fit a country random effect; the OLS residual diagnostics "
         "already hint at country-level leverage. And it should report a baseline of 0.80 R² "
         "from the seven-parameter linear snapshot before claiming that a more elaborate "
         "algorithm has found something new.")

    # ======================================================================
    # 9. LIMITATIONS
    # ======================================================================
    h1(doc, "9.  Limitations, ethics and next steps")
    h2(doc, "9.1  Statistical limitations")
    bullet(doc, "Single imputation understates uncertainty. Standard errors in Table 12 treat the filled values as known. Multiple imputation or a full Bayesian panel model would widen them, particularly on population, Hepatitis B and GDP.")
    bullet(doc, "The MAR assumption is convenient, not proven. If countries that stop reporting Hepatitis B are exactly those whose coverage is collapsing, the status median is too optimistic. The missingness flags are the planned check.")
    bullet(doc, "The OLS is not causal. Schooling, GDP and life expectancy are jointly determined. No instrumental variable, difference-in-differences or lagged structure is claimed.")
    bullet(doc, "Status mislabels (Finland, Greece) slightly contaminate the dummy. Recoding them would move a few dozen rows and would not change any headline number at the precision reported here.")
    bullet(doc, "The extract ends in 2015. Nothing in this report speaks to COVID-19, to the post-2015 SDG period, or to the most recent WHO life tables.")

    h2(doc, "9.2  Data-ethics notes")
    body(doc,
         "The file contains no individual-level records and no personal identifiers. Country-"
         "level health statistics are published by WHO and the UN for public use. Two cautions "
         "still apply. First, a ranking table that places Sierra Leone 35 years behind Germany "
         "can be read as a league table of national virtue; it is not. It is a compressed "
         "history of poverty, conflict and an epidemic. Second, imputing a never-reported "
         "Hepatitis B series with another country’s median is a statistical convenience, not a "
         "measurement of that country’s programme. Downstream users of life_expectancy_cleaned.csv "
         "should not treat imputed immunization figures as surveillance data.")

    h2(doc, "9.3  What a next week should do")
    bullet(doc, "Repair or drop the BMI field using an external source (NCD-RisC or WHO Global Health Observatory microdata).")
    bullet(doc, "Replace the single imputation with a country-clustered multiple imputation and re-estimate Table 12.")
    bullet(doc, "Add regional fixed effects (WHO region or World Bank region) and cluster standard errors by country.")
    bullet(doc, "Test the three missingness flags as additional regressors (a light MNAR diagnostic).")
    bullet(doc, "Move from association to prediction with a proper country-out cross-validation, using the 0.80 linear R² as the baseline.")

    # ======================================================================
    # 10. CONCLUSION
    # ======================================================================
    h1(doc, "10.  Conclusion")
    body(doc,
         "The WHO life-expectancy extract is a good Week 1 dataset because it is important and "
         "because it is imperfect. The raw file has irregular headers, a 44 percent complete-"
         "case hole, a documented population/GDP merge bug, a damaged BMI series and a "
         "development label that occasionally contradicts common knowledge. The workflow in "
         "this report treats each of those defects explicitly. Headers are standardised. Ten "
         "outcome-less micro-state rows are dropped. Missing covariates are filled first from "
         "the country’s own history and then from its development-status peers. Meaningful "
         "extremes are kept; merge spikes are repaired; six moderate tails are winsorised. "
         "Skewed size variables are logged; continuous features are z-scored; status is dummy-"
         "encoded; country is not one-hot encoded. The result is a 2,928 × 59 analysis file "
         "with a paper trail.")
    body(doc,
         "On that file the first-order facts are stable. Life expectancy averaged 69.2 years, "
         "ranged from 36.3 to 89, and sat 12.1 years higher in developed than in developing "
         "country–years. The world gained 4.9 years between 2000 and 2015 and the gap narrowed "
         "slightly. Schooling, the UNDP income index, adult mortality and HIV/AIDS dominate the "
         "correlation structure. A seven-parameter linear snapshot already explains 80 percent "
         "of the variance and leaves a residual developed-country premium of about one year. "
         "Those are the preliminary results. They are also the baseline against which any later, "
         "more elaborate model of this panel should be judged.")

    # ======================================================================
    # 11. REFERENCES
    # ======================================================================
    h1(doc, "11.  References")
    refs = [
        "Little, R. J. A., & Rubin, D. B. (2019). Statistical Analysis with Missing Data (3rd ed.). Wiley.",
        "Preston, S. H. (1975). The changing relation between mortality and level of economic development. Population Studies, 29(2), 231–248.",
        "R Core Team (2025). R: A language and environment for statistical computing (version 4.5.0). R Foundation for Statistical Computing.",
        "Rajarshi, K. Life Expectancy (WHO) [Data set]. Kaggle. https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who",
        "Rubin, D. B. (1976). Inference and missing data. Biometrika, 63(3), 581–592.",
        "Tukey, J. W. (1977). Exploratory Data Analysis. Addison-Wesley.",
        "United Nations Development Programme. Human Development Report technical notes: income composition of resources (HDI income index).",
        "United Nations Statistics Division. National Accounts Main Aggregates Database (GDP and population series).",
        "Wickham, H., et al. (2019). Welcome to the tidyverse. Journal of Open Source Software, 4(43), 1686.",
        "World Health Organization. Global Health Observatory data repository. https://www.who.int/data/gho",
    ]
    for rtext in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(rtext)
        set_run_font(run, size=10.5, color=SLATE)

    # ======================================================================
    # APPENDIX A
    # ======================================================================
    doc.add_page_break()
    h1(doc, "Appendix A.  Selected R code (annotated)")
    body(doc,
         "The complete executable script is week1_r_analysis/scripts/01_data_cleaning_eda.R "
         "(approximately 900 lines). The blocks below are the parts an examiner needs in order "
         "to audit the cleaning decisions. Console transcripts of every section live in "
         "week1_r_analysis/outputs/.")

    h2(doc, "A.1  Import and inspection")
    code_block(doc, """raw <- read.csv("data/Life_Expectancy_Data.csv",
                check.names = FALSE, stringsAsFactors = FALSE)
dim(raw); str(raw); summary(raw)
length(unique(raw[[1]])); range(raw$Year); table(raw$Status)
colSums(is.na(raw))
sum(duplicated(raw))
sum(duplicated(raw[, c("Country", "Year")]))""")

    h2(doc, "A.2  Missingness table")
    code_block(doc, """na_n   <- colSums(is.na(df))
na_pct <- round(100 * na_n / nrow(df), 2)
miss_tbl <- data.frame(
  variable    = names(na_n),
  n_missing   = as.integer(na_n),
  pct_missing = as.numeric(na_pct),
  n_complete  = nrow(df) - as.integer(na_n)
)
miss_tbl <- miss_tbl[order(-miss_tbl$n_missing), ]""")

    h2(doc, "A.3  Imputation")
    code_block(doc, """df <- df %>% filter(!is.na(life_expectancy))
df <- df %>% mutate(
  flag_pop_missing = as.integer(is.na(population)),
  flag_hep_missing = as.integer(is.na(hepatitis_b)),
  flag_gdp_missing = as.integer(is.na(gdp))
)
df <- df %>%
  arrange(country, year) %>%
  group_by(country) %>%
  mutate(across(all_of(impute_cols), ~ interp_one(.x, year))) %>%
  ungroup()
# status-specific median for never-observed series
status_medians <- df %>%
  group_by(status) %>%
  summarise(across(all_of(impute_cols), ~ median(.x, na.rm = TRUE)))
# ... fill by status, then a global-median safety net
stopifnot(all(colSums(is.na(df[, num_cols])) == 0))""")

    h2(doc, "A.4  Outliers, transforms, encoding")
    code_block(doc, """iqr_flags <- function(x) {
  q <- quantile(x, c(0.25, 0.75)); i <- q[2] - q[1]
  list(n = sum(x < q[1] - 1.5 * i | x > q[2] + 1.5 * i))
}
df <- df %>% mutate(across(all_of(winsor_vars), winsor01))
df <- df %>% group_by(country) %>%
  mutate(population = repair_spikes(population),
         gdp        = repair_spikes(gdp)) %>% ungroup()
df <- df %>%
  mutate(across(all_of(log_vars), ~ log1p(.x), .names = "log_{.col}")) %>%
  mutate(across(all_of(z_vars), ~ as.numeric(scale(.x)), .names = "z_{.col}")) %>%
  mutate(status_developed = as.integer(status == "Developed"),
         year_c = year - 2007.5)""")

    h2(doc, "A.5  Exploratory analysis and inference")
    code_block(doc, """summary(df$life_expectancy)
tapply(df$life_expectancy, df$status, mean)
cm <- cor(df[, corr_vars], use = "complete.obs")
cm["life_expectancy", ]
t.test(life_expectancy ~ status, data = df)          # Welch
var.test(life_expectancy ~ status, data = df)
shapiro.test(sample(df$life_expectancy, 2000))
ols <- lm(life_expectancy ~ schooling + log_gdp + adult_mortality +
            hiv_aids + bmi + status_developed + year_c, data = df)
summary(ols)
plot(ols)   # base-R four-panel diagnostics
write.csv(df, "data/life_expectancy_cleaned.csv", row.names = FALSE)""")

    h2(doc, "A.6  Example ggplot2 figure")
    code_block(doc, """ggplot(df, aes(x = life_expectancy, fill = status)) +
  geom_histogram(aes(y = after_stat(density)), bins = 32,
                 position = "identity", alpha = 0.45, colour = "white") +
  geom_density(aes(colour = status), linewidth = 0.9, fill = NA) +
  scale_fill_manual(values = c("Developed" = "#1B4F72",
                               "Developing" = "#C0392B")) +
  labs(title = "Life-Expectancy Distribution",
       x = "Life expectancy at birth (years)", y = "Density") +
  theme_minimal()""")

    # ======================================================================
    # APPENDIX B
    # ======================================================================
    h1(doc, "Appendix B.  Supplementary tables")
    h2(doc, "B.1  Full annual means")
    add_table(
        doc,
        ["Year", "N", "Global mean LE", "Developing", "Developed"],
        [
            ["2000", "183", "66.75", "64.62", "76.80"],
            ["2001", "183", "67.13", "65.01", "77.13"],
            ["2002", "183", "67.35", "65.19", "77.55"],
            ["2003", "183", "67.43", "65.21", "77.94"],
            ["2004", "183", "67.65", "65.37", "78.38"],
            ["2005", "183", "68.21", "66.01", "78.59"],
            ["2006", "183", "68.67", "66.45", "79.13"],
            ["2007", "183", "69.04", "66.86", "79.30"],
            ["2008", "183", "69.43", "67.41", "78.93"],
            ["2009", "183", "69.94", "67.89", "79.58"],
            ["2010", "183", "70.05", "67.91", "80.15"],
            ["2011", "183", "70.65", "68.52", "80.71"],
            ["2012", "183", "70.92", "68.90", "80.44"],
            ["2013", "183", "71.24", "69.23", "80.68"],
            ["2014", "183", "71.54", "69.50", "81.14"],
            ["2015", "183", "71.62", "69.69", "80.71"],
        ],
        title="Table B1. Annual mean life expectancy on the cleaned sample (n = 183 countries each year).",
    )

    h2(doc, "B.2  Clean-sample descriptive statistics")
    add_table(
        doc,
        ["Variable", "N", "Mean", "SD", "Min", "Q1", "Median", "Q3", "Max"],
        [
            ["life_expectancy", "2,928", "69.23", "9.52", "36.3", "63.1", "72.1", "75.7", "89.0"],
            ["adult_mortality", "2,928", "164.8", "124.3", "1", "74", "144", "228", "723"],
            ["infant_deaths", "2,928", "30.41", "118.1", "0", "0", "3", "22", "1,800"],
            ["alcohol", "2,928", "4.50", "4.03", "0.01", "0.68", "3.58", "7.60", "13.48"],
            ["hepatitis_b", "2,928", "76.67", "28.14", "1", "68", "89", "96", "99"],
            ["bmi", "2,928", "38.16", "19.78", "2.3", "19.4", "43.0", "56.1", "69.7"],
            ["polio", "2,928", "82.31", "23.63", "3", "77", "93", "97", "99"],
            ["hiv_aids", "2,928", "1.75", "5.09", "0.1", "0.1", "0.1", "0.8", "50.6"],
            ["gdp", "2,928", "7,559", "13,347", "11.3", "822", "1,826", "6,789", "119,173"],
            ["schooling", "2,928", "12.05", "3.29", "0.0", "10.3", "12.3", "14.3", "20.7"],
            ["income_composition", "2,928", "0.631", "0.207", "0.00", "0.504", "0.673", "0.780", "0.923"],
        ],
        title="Table 13 / B2. Descriptive statistics after cleaning (winsor and spike repair applied).",
    )

    h2(doc, "B.3  File inventory")
    add_table(
        doc,
        ["Path", "Role"],
        [
            ["data/Life_Expectancy_Data.csv", "Raw public extract (2,938 × 22)"],
            ["data/life_expectancy_cleaned.csv", "Modelling-ready file (2,928 × 59)"],
            ["scripts/01_data_cleaning_eda.R", "Full reproducible pipeline"],
            ["outputs/*.txt", "Section-by-section console transcripts"],
            ["outputs/*.csv", "Tables underlying every figure"],
            ["plots/*.png", "Publication figures and console screenshots"],
        ],
        title="Table B3. Companion files in the week1_r_analysis workspace.",
    )

    para(doc,
         "— End of report. All figures and numerical claims were generated from "
         "01_data_cleaning_eda.R on 13 August 2026. —",
         size=10, italic=True, color=MUTED, align="center",
         space_before=18, space_after=6)

    doc.save(DOC_PATH)
    print("wrote", DOC_PATH, "size", DOC_PATH.stat().st_size)


if __name__ == "__main__":
    build()
