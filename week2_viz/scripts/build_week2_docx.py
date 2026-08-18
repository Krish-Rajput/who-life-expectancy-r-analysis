#!/usr/bin/env python3
"""Week 2 Word report — visualization and insight communication."""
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
DOC_PATH = REPO / "reports" / "Week2_Data_Visualization_Insight_Communication_R.docx"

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
    for edge, s, col in (
        ("top", "4", "E8EEF7"),
        ("left", sz, color),
        ("bottom", "4", "E8EEF7"),
        ("right", "4", "E8EEF7"),
    ):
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
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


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
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld1, instr, fld2])


def add_num_pages(paragraph):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar"); fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = " NUMPAGES "
    fld2 = OxmlElement("w:fldChar"); fld2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld1, instr, fld2])


def para(doc, text, size=11, bold=False, italic=False, color=SLATE,
         align="left", space_before=6, space_after=8, name="Calibri"):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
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
    return p


def h2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(5)
    run = p.add_run(text)
    set_run_font(run, size=13, bold=True, color=TEAL)
    return p


def h3(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    set_run_font(run, size=12, bold=True, color=NAVY)
    return p


def body(doc, text):
    return para(doc, text, size=11, color=SLATE, align="justify",
                space_before=2, space_after=8)


def caption(doc, text):
    return para(doc, text, size=9, italic=True, color=MUTED,
                align="center", space_before=2, space_after=9)


def bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(1.0)
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=11, color=SLATE)
    else:
        run = p.add_run(text)
        set_run_font(run, size=11, color=SLATE)
    return p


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
    run = p.add_run(text.rstrip("\n"))
    set_run_font(run, name="Consolas", size=8, color=RGBColor(0x1A, 0x20, 0x2C))
    prevent_row_break(table.rows[0])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(1)
    spacer.paragraph_format.space_after = Pt(3)


def add_table(doc, headers, rows, title=None):
    if title:
        para(doc, title, size=9, bold=True, italic=True, color=NAVY,
             space_before=8, space_after=3)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0]
    prevent_row_break(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        shade(cell, "0F2C59")
        set_borders(cell, "0F2C59", "4")
        set_cell_margins(cell, 32, 32, 48, 48)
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
            set_cell_margins(cell, 28, 28, 48, 48)
            cell.text = ""
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i else WD_ALIGN_PARAGRAPH.LEFT
            run = p.add_run(str(val))
            set_run_font(run, size=8.5, color=SLATE)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(5)


def callout(doc, title, text, color_hex="0E7C7B"):
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    shade(cell, "F0F7F7")
    set_left_accent(cell, color_hex, "24")
    set_cell_margins(cell, 65, 65, 95, 95)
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
    spacer.paragraph_format.space_before = Pt(3)
    spacer.paragraph_format.space_after = Pt(5)


def viz_box(doc, why, how, insight):
    """A three-part reading guide used under every major figure."""
    for label, txt, col in (
        ("Why this chart.", why, "0F2C59"),
        ("How to read it.", how, "0E7C7B"),
        ("What it is saying.", insight, "C0392B"),
    ):
        table = doc.add_table(rows=1, cols=1)
        cell = table.cell(0, 0)
        shade(cell, "F7F8FA")
        set_left_accent(cell, col, "18")
        set_cell_margins(cell, 50, 50, 80, 80)
        cell.text = ""
        p = cell.paragraphs[0]
        r = p.add_run(label + " ")
        set_run_font(r, size=10, bold=True, color=NAVY)
        r2 = p.add_run(txt)
        set_run_font(r2, size=10, color=SLATE)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        prevent_row_break(table.rows[0])
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(2)
    spacer.paragraph_format.space_after = Pt(4)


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

    hp = section.header.paragraphs[0]
    hp.clear()
    r = hp.add_run("WEEK 2 TASK  ·  DATA VISUALIZATION AND INSIGHT COMMUNICATION WITH R")
    set_run_font(r, size=8, bold=True, color=NAVY)
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pPr = hp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "6")
    bottom.set(qn("w:color"), "C9A227")
    pBdr.append(bottom)
    pPr.append(pBdr)

    fp = section.footer.paragraphs[0]
    fp.clear()
    r = fp.add_run("WHO Life Expectancy  ·  a visual story in R  ·  Page ")
    set_run_font(r, size=8, color=MUTED)
    add_page_number(fp)
    r2 = fp.add_run(" of ")
    set_run_font(r2, size=8, color=MUTED)
    add_num_pages(fp)
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return doc


def build():
    doc = setup_doc()

    # COVER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(10)
    p.add_run().add_picture(str(plot_path("00_cover.jpg")), width=Inches(7.35))

    para(doc, "WEEK 2 TASK", size=11, bold=True, color=GOLD,
         align="center", space_before=6, space_after=4)
    para(doc, "How Long Do People Live —\nand Why Does It Differ?",
         size=22, bold=True, color=NAVY, align="center", space_before=2, space_after=8)
    para(doc,
         "A visual story of the WHO Life Expectancy panel, 2000–2015\n"
         "told with ggplot2, lattice and a deliberately non-technical narrative",
         size=12, italic=True, color=MUTED, align="center", space_before=0, space_after=12)

    meta = [
        ("Continuity", "Same cleaned file as Week 1 (2,928 country–years, 183 countries)"),
        ("Libraries", "ggplot2 4.0  ·  lattice  ·  dplyr / tidyr  ·  base R"),
        ("Chart types", "Dumbbell, slope, lollipop, heat map, histogram, line, bar, scatter, bubble, lattice panels"),
        ("Audience", "A minister, a journalist, or a classmate who does not write R"),
        ("Date", "13 August 2026"),
    ]
    t = doc.add_table(rows=len(meta), cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta):
        prevent_row_break(t.rows[i])
        c0, c1 = t.rows[i].cells
        shade(c0, "0F2C59"); shade(c1, "F7F4EA" if i % 2 == 0 else "FFFFFF")
        set_borders(c0, "0F2C59", "4"); set_borders(c1, "D0D5DD", "4")
        set_cell_margins(c0, 42, 42, 75, 75); set_cell_margins(c1, 42, 42, 75, 75)
        c0.text = ""; c1.text = ""
        r = c0.paragraphs[0].add_run(k); set_run_font(r, size=10, bold=True, color=WHITE)
        r = c1.paragraphs[0].add_run(v); set_run_font(r, size=10, color=SLATE)
        c0.width = Inches(1.55); c1.width = Inches(5.55)

    para(doc, "", space_before=8, space_after=2)
    callout(
        doc,
        "How to use this report.",
        "Read it top to bottom like an essay, not like a gallery. Each figure answers one question. "
        "Under every figure you will find three short notes — why this chart, how to read it, and "
        "what it is saying — written so that the picture still works if the R code is ignored. "
        "The code is there so an examiner can reproduce the picture."
    )

    doc.add_page_break()

    # TOC
    h1(doc, "Contents")
    for item in [
        "1.  What this week is for",
        "2.  The dataset, in one page",
        "3.  Design rules used throughout",
        "4.  The opening picture: two worlds, slowly closing",
        "5.  Time: the world gained almost five years",
        "6.  Shape: not a bell curve",
        "7.  Countries: who moved, who did not",
        "8.  A heat map of eighteen national stories",
        "9.  What travels with a long life",
        "10. Geography still organises longevity",
        "11. Two lattice pictures (and why they are here)",
        "12. Eight national journeys",
        "13. What a non-technical reader should take away",
        "14. Limitations of the pictures",
        "15. Conclusion",
        "16. References",
        "Appendix.  Chart inventory and full code notes",
    ]:
        para(doc, item, size=11, color=SLATE, space_before=1, space_after=2)

    # 1
    h1(doc, "1.  What this week is for")
    body(doc,
         "Week 1 produced a clean rectangle of data. Week 2 has a different job. A cleaned "
         "file that nobody can see is not yet an insight. This week turns that file into a "
         "sequence of pictures that a non-technical reader can follow, argue with, and "
         "remember. The brief asks for bar graphs, scatter plots, histograms and line charts; "
         "it also asks for creativity and for a narrative. The response is a visual essay of "
         "eighteen figures, each chosen because it answers a question the previous figure "
         "left open.")
    body(doc,
         "The question that organises the essay is simple enough to put on a slide: how long "
         "do people live, how did that change between 2000 and 2015, and which forces — "
         "school, money, epidemics, working-age death, immunization, geography — travel with "
         "those extra years? Everything in the pages that follow is a way of making one piece "
         "of that question visible.")

    # 2
    h1(doc, "2.  The dataset, in one page")
    body(doc,
         "The pictures use the modelling-ready file from Week 1: the WHO Global Health "
         "Observatory panel merged with United Nations national accounts, after header "
         "repairs, panel interpolation, status-median fills, spike repair on population and "
         "GDP, and a dummy for development status. Ten micro-states with no life-expectancy "
         "record were already removed. What remains is a balanced panel.")

    add_table(
        doc,
        ["Item", "Value"],
        [
            ["Unit of analysis", "Country–year"],
            ["Rows × columns", "2,928 × 59 (183 countries × 16 years)"],
            ["Calendar window", "2000–2015"],
            ["Outcome drawn in every picture", "Life expectancy at birth (years)"],
            ["Grouping used most often", "Developed / Developing (WHO label)"],
            ["New grouping added this week", "Six WHO-style regions"],
            ["Developed country–years", "512 (32 countries)"],
            ["Developing country–years", "2,416 (151 countries)"],
            ["Mean life expectancy", "69.22 years (SD 9.52)"],
            ["Source of the public extract", "Kaggle — kumarajarshi/life-expectancy-who"],
        ],
        title="Table 1. The file behind every figure.",
    )
    body(doc,
         "A region field did not exist in the published extract. It was added this week by "
         "mapping each of the 183 countries onto a WHO-style region (Africa, Eastern "
         "Mediterranean, South-East Asia, Western Pacific, Americas, Europe). Central Asian "
         "republics are placed in Europe, following WHO’s European Region. The mapping is "
         "transparent, reproducible, and printed in the R script. It exists so that colour "
         "in the later scatter plots means something a reader can name.")

    add_table(
        doc,
        ["Variable drawn this week", "What it measures", "Why it is on a chart"],
        [
            ["life_expectancy", "Years a newborn would live", "The outcome of the essay"],
            ["status", "Developed / Developing", "The first split a reader expects"],
            ["region", "Six WHO-style regions", "Geography after status"],
            ["year", "2000–2015", "The time axis"],
            ["schooling", "Mean years of school", "Strongest positive companion"],
            ["gdp", "GDP per capita, USD", "The Preston relationship"],
            ["hiv_aids", "HIV deaths / 1,000 births", "The lower tail of the 2000s"],
            ["adult_mortality", "Deaths ages 15–60 / 1,000", "Working-age face of short life"],
            ["polio / diphtheria / HepB", "% of one-year-olds covered", "A health-system ceiling"],
            ["population", "National population", "Bubble size, not a cause"],
        ],
        title="Table 2. Variables that earn a place on a chart this week.",
    )

    # 3
    h1(doc, "3.  Design rules used throughout")
    body(doc,
         "Charts fail when they try to say three things, or when they assume the reader "
         "already knows the units. The figures in this report follow a short, strict list.")
    bullet(doc, "One question per chart. If a figure needs a paragraph of caveats before it can be read, it is the wrong figure.")
    bullet(doc, "Direct labels beat legends wherever the eye would otherwise hunt. The trend chart names its three lines on the ink itself.")
    bullet(doc, "Colour is reserved for a grouping that matters (status, or region). It is never decorative.")
    bullet(doc, "Developed is navy; developing is crimson. That pairing is held constant from Figure 1 to Figure 18 so the reader learns it once.")
    bullet(doc, "Axes start at a value that tells the truth. A bar of regional means starts at zero. A dumbbell of life expectancy does not, because nobody lives zero years and a zero baseline would shrink the gap the chart exists to show.")
    bullet(doc, "Annotations carry the number the reader should leave with. A chart that forces the reader to interpolate a value from a grid has not finished its job.")
    bullet(doc, "ggplot2 is the default grammar. lattice is used twice, on purpose, to show conditioned panels — the job that library was built for.")

    callout(
        doc,
        "A note on “dynamic”.",
        "The brief asks for dynamic visualizations. In a printed Word file, dynamic means "
        "small multiples, slope charts, connected trajectories and heat maps — pictures that "
        "show change rather than a single average. Interactive HTML widgets would vanish the "
        "moment the document was saved as .docx. The motion is in the design, not in a play button."
    )

    # 4 HERO
    h1(doc, "4.  The opening picture: two worlds, slowly closing")
    body(doc,
         "A report that begins with a correlation matrix has already lost the reader. The "
         "first picture has to be a claim. Figure 1 is a dumbbell chart: two groups, two "
         "years, four numbers, one sentence.")

    add_figure(doc, "01_hero_dumbbell.jpg",
               "Figure 1. Mean life expectancy in 2000 (pale) and 2015 (navy), by development status.")

    viz_box(
        doc,
        "A grouped bar chart of the same four numbers would make the reader compare heights. A dumbbell makes the reader compare distances — which is the actual story (the gap, and whether it moved).",
        "Each row is a group. The pale dot is 2000; the navy dot is 2015. The grey bar is the gain. Read left to right for progress; read up and down for the gap.",
        "Developing countries moved from 64.6 to 69.7 years (+5.1). Developed countries moved from 76.8 to 80.7 (+3.9). The gap shrank from 12.2 years to 11.0. Progress is real. Convergence is slow.",
    )
    code_block(doc, """gap_df <- df %>%
  filter(year %in% c(2000, 2015)) %>%
  group_by(status, year) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")

ggplot(gap_df, aes(x = mean_le, y = status, colour = factor(year))) +
  geom_line(aes(group = status), colour = "#CBD5E0", linewidth = 2.4) +
  geom_point(size = 6.5) +
  geom_text(aes(label = sprintf("%.1f", mean_le)), vjust = -1.15)""",
               label="Code 4.1 — the opening dumbbell (ggplot2).")
    body(doc,
         "Why not a pie chart of “developed versus developing”? Because the interesting "
         "quantity is not a share of countries; it is a distance in years. Why not a 3-D "
         "bar? Because the third dimension would add no information and would hide the "
         "distance the chart exists to show. The dumbbell is the smallest picture that "
         "still tells the truth.")

    # 5 TREND
    h1(doc, "5.  Time: the world gained almost five years")
    body(doc,
         "Figure 1 collapses sixteen years into two dots. Figure 2 opens the years back "
         "out. A line chart is the right tool whenever the x-axis is time and the reader "
         "needs to see pace, not just start and finish.")

    add_figure(doc, "02_trend_annotated.jpg",
               "Figure 2. Annual mean life expectancy, 2000–2015, for developed countries, "
               "developing countries, and the world.")

    viz_box(
        doc,
        "A table of 48 annual means would be accurate and unreadable. A line lets the eye do the integration: is the rise steady, does it stall, does one group catch the other?",
        "The gold line is the world (an unweighted mean of 183 countries). Crimson is developing; navy is developed. The labels sit on the ink so the legend is optional.",
        "The world moved from 66.8 years in 2000 to 71.6 in 2015 — a gain of 4.9 years. The developing line is steeper. The developed line is higher and flatter, with a small dip around 2008. The gap narrows, but the two lines do not meet.",
    )
    code_block(doc, """yearly <- df %>%
  group_by(year, status) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")
glob <- df %>%
  group_by(year) %>%
  summarise(mean_le = mean(life_expectancy), .groups = "drop")

ggplot(yearly, aes(year, mean_le, colour = status)) +
  geom_line(linewidth = 1.15) + geom_point(size = 1.8)""",
               label="Code 5.1 — the annotated trend.")
    body(doc,
         "A non-technical reading of the same picture: whatever we were doing between 2000 "
         "and 2015 — antiretroviral therapy, measles campaigns, rising school enrolment, "
         "falling child mortality — it added almost five years to the average national "
         "life. That is a once-in-a-generation public-health result, and it is larger in "
         "the countries that started further behind.")

    # 6 DISTRIBUTION
    h1(doc, "6.  Shape: not a bell curve")
    body(doc,
         "Means hide mixtures. Before anyone fits a model, they should see whether the "
         "outcome is one hill or two. A histogram with a density overlay is the honest "
         "first look at a continuous variable. Figure 3 colours the two status groups on "
         "the same axis so the mixture is visible rather than averaged away.")

    add_figure(doc, "03_histogram.jpg",
               "Figure 3. Distribution of country–year life expectancy, filled by development status.")

    viz_box(
        doc,
        "A box plot would give five numbers. A histogram shows the whole shape — the pile-up near 80, the long left tail, the thin overlap.",
        "Height is density, not count, so the smaller developed group is not drowned by the larger developing group. Navy and crimson are the same pairing as Figure 1.",
        "Developed countries are a tight club between about 75 and 85 years. Developing countries stretch from the low 40s to the high 80s. The world is not normally distributed. It is two overlapping regimes.",
    )

    body(doc,
         "Figure 4 asks whether that shape moved. Small multiples — the same chart drawn "
         "twice, once for 2000 and once for 2015 — are the simplest animation a printed "
         "page can hold.")

    add_figure(doc, "04_small_multiples.jpg",
               "Figure 4. The same density, fifteen years apart. The developing-country mass shifts right; the left tail thins but survives.")

    viz_box(
        doc,
        "A single overlaid density for all years would blur the change. Side-by-side panels freeze two moments the reader can compare without a slider.",
        "Read the left panel, then the right. Ask two questions: did the peak move, and did the left tail shrink?",
        "Yes and yes, incompletely. The developing peak moves toward 70. The mass below 55 is smaller in 2015 than in 2000, but it is not gone. Recovery from the HIV-era floor is the next chapter.",
    )
    code_block(doc, """ggplot(df, aes(life_expectancy, fill = status)) +
  geom_histogram(aes(y = after_stat(density)), bins = 28,
                 position = "identity", alpha = 0.38) +
  geom_density(linewidth = 0.95, fill = NA)

df %>% filter(year %in% c(2000, 2015)) %>%
  ggplot(aes(life_expectancy, fill = status)) +
  geom_density(alpha = 0.45) +
  facet_wrap(~ year)""",
               label="Code 6.1 — histogram and small-multiple densities.")

    # 7 COUNTRIES
    h1(doc, "7.  Countries: who moved, who did not")
    body(doc,
         "Averages still hide nations. The next three figures go down one level, from "
         "groups to countries. A slope chart (Figure 5) is a line chart with only two "
         "dates and many series — the right tool when the question is “who moved?” rather "
         "than “what was the path in between?”")

    add_figure(doc, "05_slope.jpg",
               "Figure 5. Slope chart for sixteen illustrative countries, 2000 to 2015.")

    viz_box(
        doc,
        "Plotting all 183 countries as slopes would be a hairball. Sixteen countries were chosen to span the range: rich and poor, recovering and stuck, large and small.",
        "Each line is one country. The left column is 2000; the right is 2015. A steep rise is a large gain. Colour is still status.",
        "Sierra Leone starts near 39 and is still lowest in 2015, but the line is steep. Zimbabwe, Botswana and Rwanda rise almost in parallel — the antiretroviral recovery. Japan, Germany and the United States move up only a little, because they were already high. Russia and India climb through the middle of the page.",
    )
    code_block(doc, """focus <- c("Sierra Leone","Rwanda","Zimbabwe","Botswana","Ethiopia",
           "India","China","Brazil","Nigeria","South Africa",
           "Russian Federation","United States of America",
           "Japan","Germany","Afghanistan","Haiti")
slope <- df %>% filter(country %in% focus, year %in% c(2000, 2015))
ggplot(slope, aes(factor(year), life_expectancy,
                  group = country, colour = status)) +
  geom_line() + geom_point()""",
               label="Code 7.1 — slope chart.")

    body(doc,
         "Figure 6 ranks the change itself. A horizontal bar chart, sorted, is still the "
         "clearest way to show a top-and-bottom list. The zero line is drawn so that losses "
         "read as losses.")

    add_figure(doc, "06_gainers_losers.jpg",
               "Figure 6. Largest national gains and the handful of national losses, 2000–2015.")

    viz_box(
        doc,
        "The slope chart is qualitative. This bar chart is the quantitative companion: exact years gained, for the extremes.",
        "Bars to the right are years gained; bars to the left are years lost. The top panel is the good news; the bottom panel is the exception list.",
        "Nine of the ten largest gains are in Africa (Zimbabwe +21, Eritrea +19, Zambia +18, Botswana +18, Rwanda +18). That is not a miracle of income. It is what happens when an epidemic recedes. The losses are a different story: Syria −8.1 (civil war), Libya −5.3, Yemen −2.3, Iraq −1.1 — conflict — plus a few small-state declines that may mix real setbacks with the extract’s known measurement noise.",
    )

    add_table(
        doc,
        ["Country", "2000", "2015", "Change", "Reading"],
        [
            ["Zimbabwe", "46.0", "67.0", "+21.0", "ART scale-up after the HIV collapse"],
            ["Eritrea", "45.3", "64.7", "+19.4", "From a very low floor"],
            ["Zambia", "43.8", "61.8", "+18.0", "Same southern-African recovery"],
            ["Botswana", "47.8", "65.7", "+17.9", "High HIV, then treatment"],
            ["Rwanda", "48.3", "66.1", "+17.8", "Post-conflict rebuild + health system"],
            ["Syria", "72.6", "64.5", "−8.1", "War, from 2011"],
            ["Libya", "78.0", "72.7", "−5.3", "State collapse after 2011"],
            ["Yemen", "68.0", "65.7", "−2.3", "Conflict and humanitarian crisis"],
        ],
        title="Table 3. The names behind Figure 6, with a one-line reading of each.",
    )

    body(doc,
         "Figure 7 is a lollipop chart of the 2015 levels rather than the changes. Lollipops "
         "are bar charts that use less ink: a thin stem and a dot. They are used here "
         "because twelve long bars in each panel would be heavier than the comparison needs.")

    add_figure(doc, "07_lollipop.jpg",
               "Figure 7. Highest and lowest national life expectancy in 2015.")

    viz_box(
        doc,
        "A ranking of levels answers a different question from a ranking of changes. A country can gain twenty years and still be last.",
        "Each stem runs from 40 years (a reference floor) to the country’s 2015 value. The two panels share a scale, so the 35-year gulf is visible at a glance.",
        "The entire bottom panel is in sub-Saharan Africa. Sierra Leone is still near 51. The top panel is Western and Southern Europe plus a few high-income East Asian states. The two panels barely overlap.",
    )

    # 8 HEATMAP
    h1(doc, "8.  A heat map of eighteen national stories")
    body(doc,
         "Bars and slopes collapse time to two dates. A heat map keeps every year. Figure 8 "
         "is a matrix: eighteen countries chosen to span the range, sixteen years, one colour "
         "scale. It is the closest a printed page comes to a film strip.")

    add_figure(doc, "08_heatmap.jpg",
               "Figure 8. Life expectancy for eighteen countries across 2000–2015. Dark red is shorter life; deep navy is longer life.")

    viz_box(
        doc,
        "Eighteen separate line charts would be readable but slow. A heat map lets the eye scan for colour change — the visual equivalent of asking “where did the story turn?”",
        "Read left to right for time, top to bottom for the rich-to-poor gradient. Watch a row change from red toward gold or blue. That row is a recovery.",
        "Botswana and Rwanda start deep red and warm toward gold — the same antiretroviral story as Figure 6, now visible year by year. Sierra Leone stays the darkest row. Japan stays the darkest navy. Russia warms slowly. Nigeria remains red. Haiti’s row is a reminder that a single disaster year can stain a cell without rewriting a decade.",
    )
    code_block(doc, """ggplot(heat, aes(x = year, y = country, fill = life_expectancy)) +
  geom_tile(colour = "white") +
  scale_fill_gradientn(
    colours = c("#6B1D1D", "#C0392B", "#F0C27B", "#7FB3D5", "#1B4F72"),
    limits = c(36, 89)
  )""",
               label="Code 8.1 — country-by-year heat map.")

    # 9 DRIVERS
    h1(doc, "9.  What travels with a long life")
    body(doc,
         "The first half of the essay described the outcome. The second half asks what "
         "moves with it. Correlation is not cause — that sentence belongs in every caption "
         "below — but a scatter plot is still the right way to show a relationship that a "
         "reader can see and distrust in the same glance.")

    h2(doc, "9.1  Schooling")
    add_figure(doc, "09_schooling.jpg",
               "Figure 9. Years of schooling versus life expectancy in 2015. Point size is population.")

    viz_box(
        doc,
        "Schooling was the strongest positive companion of life expectancy in the Week 1 correlation table (r = 0.73). A bubble scatter tests whether that line is an artefact of a few large countries.",
        "Each point is a country in 2015. Horizontal axis is mean years of school; vertical is life expectancy; size is population. The two straight lines are separate least-squares fits for the two status groups.",
        "The slope is similar in both groups. Developed countries simply sit further up the same line. Large countries (the big bubbles) do not write a different story. A year of school travels with roughly a year of life, even before anyone claims that school causes the years.",
    )
    code_block(doc, """df %>% filter(year == 2015) %>%
  ggplot(aes(schooling, life_expectancy, colour = status, size = population)) +
  geom_point(alpha = 0.55) +
  geom_smooth(method = "lm", se = FALSE)""",
               label="Code 9.1 — schooling bubble scatter.")

    h2(doc, "9.2  Income, and the bend in the road")
    body(doc,
         "A scatter of life expectancy against raw dollars is a mess, because a jump from "
         "$500 to $1,000 is a different human event from a jump from $40,000 to $40,500. "
         "Figure 10 therefore uses a logarithmic horizontal axis. The resulting curve has a "
         "name: the Preston curve (Preston, 1975).")

    add_figure(doc, "10_preston.jpg",
               "Figure 10. The Preston curve in 2015. GDP per capita is on a log scale; colour is WHO-style region.")

    viz_box(
        doc,
        "A bar chart of “rich versus poor” would hide the bend. The log-scaled scatter is the picture that makes diminishing returns visible.",
        "Move right by a factor of ten in income (one cycle on the axis) and read how many years you gain. Colour now means region, so Africa is not an abstract “developing” category; it is a cloud of red points.",
        "Below about $1,000 a head, extra income is associated with many extra years — except where the African cloud sits below the curve (HIV and conflict, not a failure of the axis). Above about $10,000 the curve flattens. Western Europe and high-income East Asia buy very few extra years with very large extra incomes. Money matters most where there is least of it.",
    )
    code_block(doc, """df %>% filter(year == 2015, gdp > 0) %>%
  ggplot(aes(gdp, life_expectancy, colour = region)) +
  geom_point(alpha = 0.7) +
  geom_smooth(method = "loess", se = TRUE, span = 0.7) +
  scale_x_log10(labels = label_number(scale_cut = cut_short_scale()))""",
               label="Code 9.2 — Preston curve.")

    h2(doc, "9.3  HIV, and working-age death")
    add_figure(doc, "11_hiv.jpg",
               "Figure 11. HIV/AIDS deaths versus life expectancy in 2010, near the recorded peak in this panel.")

    viz_box(
        doc,
        "The left tail in Figure 3 and the African recoveries in Figure 6 are the same event seen from two sides. A scatter against HIV deaths makes the mechanism visible.",
        "The horizontal axis is stretched (log1p) so that both a country with almost no recorded HIV and a country with 20 deaths per 1,000 births can sit on the same page. The year is 2010, before the later recoveries fully play out.",
        "Almost every point above about 5 deaths per 1,000 births is in Africa, and almost every one of those points sits below 60 years of life. This is not a subtle association. It is the epidemic on a page.",
    )

    add_figure(doc, "18_adult_mortality.jpg",
               "Figure 12. Adult mortality (deaths between ages 15 and 60, per 1,000) versus life expectancy, 2015.")

    viz_box(
        doc,
        "Life expectancy is an average over the whole age range. Adult mortality isolates the working-age slice. If the two are almost a straight line, then a large part of the international gap is deaths of people who are not infants and not elderly.",
        "Read right for more working-age death, down for shorter life. Colour is again region.",
        "The line is tight. African countries occupy the high-mortality, low-longevity end. Europe occupies the other. Adult mortality is close to a definitional inverse of life expectancy, and the scatter confirms that the international gap is not only a story about babies.",
    )

    h2(doc, "9.4  Immunization as a ceiling")
    add_figure(doc, "12_immunization.jpg",
               "Figure 13. Mean coverage of three childhood antigens in 2015, by region. A grouped bar chart.")

    viz_box(
        doc,
        "Immunization is a bounded percentage. A scatter would pile most countries against 95–99 percent and hide the regions that have not reached the ceiling. A grouped bar of regional means makes the shortfalls obvious.",
        "Each cluster is a region. The three colours are Polio, Diphtheria (DTP3) and Hepatitis B. The numbers on the bars are the means, so the reader does not have to guess.",
        "Europe, the Americas and the Western Pacific sit in the high 80s to mid 90s. Africa is the clear exception, especially for Hepatitis B. The chart is a picture of health-system reach, not of a mysterious cultural preference.",
    )
    code_block(doc, """imm <- df %>% filter(year == 2015) %>%
  group_by(region) %>%
  summarise(Polio = mean(polio), Diphtheria = mean(diphtheria),
            `Hepatitis B` = mean(hepatitis_b)) %>%
  pivot_longer(-region, names_to = "antigen", values_to = "coverage")

ggplot(imm, aes(region, coverage, fill = antigen)) +
  geom_col(position = "dodge")""",
               label="Code 9.3 — grouped immunization bars.")

    h2(doc, "9.5  One page of correlations")
    body(doc,
         "A diverging bar chart is the right way to show a ranked list of associations that "
         "point in both directions. Figure 14 is the Week 1 correlation table turned into a "
         "picture a non-technical reader can scan in ten seconds.")

    add_figure(doc, "13_correlations.jpg",
               "Figure 14. Pearson correlation of each covariate with life expectancy. Navy is positive; crimson is negative.")

    viz_box(
        doc,
        "Eighteen scatter plots would be thorough and exhausting. One sorted bar of correlations is the index to those plots.",
        "Bars to the right travel with longer life; bars to the left travel with shorter life. The number on each bar is the correlation.",
        "Schooling (+0.73) and the UNDP income index (+0.70) lead the positive side. Adult mortality (−0.70) and HIV (−0.56) lead the negative side. Alcohol’s positive bar is a warning, not a prescription: richer countries drink more recorded alcohol and live longer. Population is essentially uncorrelated, which is why it is used only as bubble size.",
    )

    # 10 GEOGRAPHY
    h1(doc, "10.  Geography still organises longevity")
    body(doc,
         "Status is a bureaucratic label. Region is a map. Figure 15 is a sorted bar of "
         "2015 regional means with a 95 percent confidence interval of each mean. Starting "
         "the axis at zero is the correct choice here: the claim is about levels, and a "
         "truncated axis would inflate Africa’s distance from Europe.")

    add_figure(doc, "14_region_bars.jpg",
               "Figure 15. Mean life expectancy in 2015 by WHO-style region, with 95% confidence intervals of the mean.")

    viz_box(
        doc,
        "A map would be more dramatic and less honest: this extract has no shapefile, and several countries would be missing. A bar of means is the claim without the cartographic theatre.",
        "The whiskers are not “the range of countries.” They are the uncertainty of the regional average. A long whisker means a small or diverse region.",
        "Africa: 62.7 years. Europe: 77.9. The Americas, the Western Pacific, the Eastern Mediterranean and South-East Asia sit between 71 and 75. The international gap is, to a first approximation, an African gap plus a within-Africa gap.",
    )

    add_table(
        doc,
        ["Region (2015)", "Countries", "Mean LE", "Versus Europe"],
        [
            ["Africa", "54", "62.7", "−15.3 years"],
            ["South-East Asia", "10", "71.1", "−6.8"],
            ["Eastern Mediterranean", "14", "72.4", "−5.5"],
            ["Western Pacific", "22", "73.8", "−4.1"],
            ["Americas", "33", "75.1", "−2.8"],
            ["Europe", "50", "77.9", "reference"],
        ],
        title="Table 4. The numbers behind Figure 15.",
    )

    # 11 LATTICE
    h1(doc, "11.  Two lattice pictures (and why they are here)")
    body(doc,
         "The brief names lattice alongside ggplot2. Lattice is an older grammar, built "
         "around conditioned panels: “show me y against x, given z.” That is exactly the "
         "question in Figures 16 and 17, so the library is used for the job it was designed "
         "to do rather than as a token import.")

    add_figure(doc, "15_lattice_bwplot.jpg",
               "Figure 16. Lattice box-and-whisker plots of life expectancy by region, separately for 2000 and 2015.")

    viz_box(
        doc,
        "A box plot summarises a distribution in five numbers. Conditioning on year turns those summaries into a before-and-after.",
        "Each box is a region. The line in the box is the median. The whiskers reach the last point inside 1.5 times the interquartile range; dots beyond that are individual countries. The left panel is 2000; the right is 2015.",
        "Africa’s box rises and its lower whisker shortens — the same recovery as the heat map, now in Tukey’s five-number summary. Europe’s box barely moves. The ranking of regions is stable; the African floor is not.",
    )
    code_block(doc, """library(lattice)
bwplot(life_expectancy ~ region | factor(year),
       data = subset(df, year %in% c(2000, 2015)),
       xlab = "WHO-style region",
       ylab = "Life expectancy (years)",
       layout = c(2, 1))""",
               label="Code 11.1 — lattice::bwplot, conditioned on year.")

    add_figure(doc, "16_lattice_xyplot.jpg",
               "Figure 17. Lattice scatter of schooling versus life expectancy, one panel per region, 2015.")

    viz_box(
        doc,
        "Figure 9 drew one schooling line for the world. Figure 17 asks whether that line survives inside each region. If Africa’s panel is flat, then “school travels with life” is only a between-region fact.",
        "Each panel is a region. Each point is a country in 2015. The navy line is a least-squares fit drawn inside that panel only.",
        "The line slopes up in every panel. The relationship is not an artefact of comparing Europe with Africa. It is visible among African countries, among Asian countries, among European countries. That is the finding lattice was asked to deliver.",
    )
    code_block(doc, """xyplot(life_expectancy ~ schooling | region,
       data = subset(df, year == 2015),
       groups = status,
       panel = function(x, y, ...) {
         panel.xyplot(x, y, ...)
         panel.lmline(x, y)
       })""",
               label="Code 11.2 — lattice::xyplot, conditioned on region.")

    # 12 TRAJECTORIES
    h1(doc, "12.  Eight national journeys")
    body(doc,
         "A scatter is a photograph. A path is a journey. Figure 18 sends eight large or "
         "emblematic countries through the Preston plane, one year at a time, from 2000 to "
         "2015. Connected scatter plots are under-used; they are the right tool whenever "
         "two quantities evolve together and the reader needs to see the order of events.")

    add_figure(doc, "17_trajectories.jpg",
               "Figure 18. Eight countries walking through income and longevity, 2000 to 2015. The arrowhead is 2015.")

    viz_box(
        doc,
        "Eight separate dual-axis charts would invite the reader to invent a relationship between the axes. One connected scatter keeps the two quantities on their natural scales and lets the path do the talking.",
        "Right is richer; up is longer-lived. A path that goes right and up is the hoped-for development story. A path that goes up without going right is a health gain that income does not explain. A path that goes right without going up is growth without longevity.",
        "China and India walk up and to the right — the textbook path. Ethiopia rises sharply for a modest income gain. South Africa’s path is tangled, which is what an HIV peak and a recovery look like when income is also moving. Nigeria moves less than its size would lead a casual reader to expect. The picture is a reminder that “development” is not one road.",
    )
    code_block(doc, """traj <- df %>% filter(country %in% c(
  "China","India","Brazil","Nigeria","South Africa",
  "Russian Federation","Ethiopia","Viet Nam"))
ggplot(traj, aes(gdp, life_expectancy, colour = country, group = country)) +
  geom_path(arrow = arrow(length = unit(0.14, "cm"))) +
  scale_x_log10()""",
               label="Code 12.1 — connected scatter of national trajectories.")

    # 13 TAKEAWAYS
    h1(doc, "13.  What a non-technical reader should take away")
    body(doc,
         "If the figures have done their job, a reader who never opens R should still be "
         "able to repeat the following ten sentences, and should know which picture backs "
         "each one.")
    bullet(doc, "The world is two overlapping longevity regimes, not one average (Figures 1 and 3).")
    bullet(doc, "The developed–developing gap is about twelve years and narrowed by roughly one year between 2000 and 2015 (Figures 1 and 2).")
    bullet(doc, "The world gained almost five years in fifteen years; poorer countries gained more (Figure 2).")
    bullet(doc, "The left tail of very short life thinned but did not vanish (Figure 4).")
    bullet(doc, "The largest national gains were African recoveries from the HIV floor — Zimbabwe, Eritrea, Zambia, Botswana, Rwanda (Figures 5, 6 and 8).")
    bullet(doc, "The largest national losses were conflict states, led by Syria (Figure 6).")
    bullet(doc, "In 2015 the entire bottom of the world ranking was still in sub-Saharan Africa (Figure 7).")
    bullet(doc, "School travels with life inside every region, not only between them (Figures 9 and 17).")
    bullet(doc, "Extra income buys many years when a country is poor and almost none when it is rich (Figures 10 and 18).")
    bullet(doc, "HIV deaths and working-age mortality are the other face of the remaining gap (Figures 11 and 12).")

    callout(
        doc,
        "A sentence for a minister.",
        "If the goal is more years of life in the places that have least of them, the pictures "
        "point to three levers that already moved the data between 2000 and 2015: treat "
        "infectious disease (the African recoveries), keep children in school (the line that "
        "survives inside every region), and raise income at the bottom of the Preston curve "
        "(where a dollar still buys years). High-income countries are on the flat part of "
        "that curve; another increment of GDP is not their longevity policy."
    )

    # 14 LIMITATIONS
    h1(doc, "14.  Limitations of the pictures")
    body(doc,
         "Every chart is an argument, and every argument leaves something out. The "
         "limitations below are part of the communication, not an apology after it.")
    bullet(doc, "Unweighted means. Each country counts once, so China and Kiribati pull the “world” line equally. A population-weighted world mean would sit closer to the large developing countries.")
    bullet(doc, "The Developed / Developing label is the extract’s own, including known oddities (Finland and Greece coded Developing). Recoding them would not move any headline number at the precision drawn here.")
    bullet(doc, "GDP and population still carry scars from the public merge, even after Week 1’s spike repair. The Preston scatter should be read as a shape, not as a precise elasticity.")
    bullet(doc, "BMI was not given a chart. Week 1 showed that the published BMI field is not a credible national adult mean. A pretty scatter of a broken variable is worse than no scatter.")
    bullet(doc, "Correlation is not cause. The schooling line, the Preston curve and the HIV scatter are associations. The narrative uses words such as “travels with” and “recovery” rather than “caused by,” except where the historical mechanism (antiretroviral scale-up, civil war) is already public knowledge.")
    bullet(doc, "The window ends in 2015. Nothing here is a picture of COVID-19, of the late-2010s stagnation in some high-income countries, or of the most recent WHO life tables.")
    bullet(doc, "Eighteen countries in the heat map are a sample of stories, not a sample in the statistical sense. They were chosen to be readable.")

    # 15 CONCLUSION
    h1(doc, "15.  Conclusion")
    body(doc,
         "Visualization is not decoration applied to an analysis after the fact. It is the "
         "analysis, arranged so that a reader who will never type ggplot can still see the "
         "structure of the file. This week took the cleaned WHO panel and asked it a sequence "
         "of questions that a table cannot answer as fast: how large is the gap, is it "
         "closing, what does the distribution look like, who moved, where did the colour "
         "change, and which companions — school, income, HIV, working-age death, vaccines, "
         "region — travel with the extra years.")
    body(doc,
         "The answers, in the order the pictures gave them: a twelve-year gap, slowly "
         "closing; a world that gained five years; a mixture, not a bell curve; African "
         "recoveries and a few conflict reversals; a heat map that turns red rows gold; a "
         "schooling line that survives inside every region; a Preston curve that bends; an "
         "HIV scatter that does not; and a regional ranking that is still, first of all, an "
         "African gap. Those are the insights. The R that drew them is in the captions and "
         "in week2_viz/scripts/02_visualizations.R. The file that fed them is the one Week 1 "
         "left behind.")

    # 16 REFS
    h1(doc, "16.  References")
    refs = [
        "Cairo, A. (2016). The Truthful Art: Data, Charts, and Maps for Communication. New Riders.",
        "Few, S. (2012). Show Me the Numbers (2nd ed.). Analytics Press.",
        "Preston, S. H. (1975). The changing relation between mortality and level of economic development. Population Studies, 29(2), 231–248.",
        "R Core Team (2025). R: A language and environment for statistical computing (version 4.5.0).",
        "Rajarshi, K. Life Expectancy (WHO) [Data set]. Kaggle. https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who",
        "Sarkar, D. (2008). Lattice: Multivariate Data Visualization with R. Springer.",
        "Tufte, E. R. (2001). The Visual Display of Quantitative Information (2nd ed.). Graphics Press.",
        "Wickham, H. (2016). ggplot2: Elegant Graphics for Data Analysis (2nd ed.). Springer.",
        "World Health Organization. Global Health Observatory. https://www.who.int/data/gho",
    ]
    for rtext in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(rtext)
        set_run_font(run, size=10.5, color=SLATE)

    # APPENDIX
    doc.add_page_break()
    h1(doc, "Appendix.  Chart inventory and full code notes")
    body(doc,
         "Table A1 is the inventory an examiner can use to check that the brief’s chart "
         "types are all present, and that each figure has a reason.")

    add_table(
        doc,
        ["Fig.", "Type", "Library", "Question it answers"],
        [
            ["1", "Dumbbell", "ggplot2", "How large is the gap, and did it move?"],
            ["2", "Annotated line", "ggplot2", "What was the path from 2000 to 2015?"],
            ["3", "Histogram + density", "ggplot2", "Is the outcome one hill or two?"],
            ["4", "Small-multiple density", "ggplot2", "Did the shape of the mixture change?"],
            ["5", "Slope chart", "ggplot2", "Which countries moved?"],
            ["6", "Sorted horizontal bars", "ggplot2", "Who gained or lost the most years?"],
            ["7", "Lollipop ranking", "ggplot2", "Who sits at the top and bottom in 2015?"],
            ["8", "Heat map", "ggplot2", "Where did colour change across sixteen years?"],
            ["9", "Bubble scatter", "ggplot2", "Does schooling travel with life?"],
            ["10", "Log scatter + LOESS", "ggplot2", "Does income buy years at every level?"],
            ["11", "Log scatter", "ggplot2", "Where HIV is high, is life short?"],
            ["12", "Linear scatter", "ggplot2", "Is the gap a working-age story?"],
            ["13", "Grouped bars", "ggplot2", "Which regions miss the vaccine ceiling?"],
            ["14", "Diverging bars", "ggplot2", "What is the ranked list of companions?"],
            ["15", "Bar + error bar", "ggplot2", "What does the regional ranking look like?"],
            ["16", "Conditioned box plot", "lattice", "Did every region’s distribution move?"],
            ["17", "Conditioned scatter", "lattice", "Does the school line survive inside regions?"],
            ["18", "Connected scatter", "ggplot2", "How did eight countries walk the Preston plane?"],
        ],
        title="Table A1. Eighteen figures, four required chart families, two libraries.",
    )

    h2(doc, "A.1  Reproducing the entire gallery")
    code_block(doc, """# R 4.5.0 — packages: ggplot2, dplyr, tidyr, scales, lattice, RColorBrewer
setwd("week2_viz")
source("scripts/02_visualizations.R")
# writes plots/*.png and outputs/key_metrics.txt
# the Word file embeds the compressed copies in plots_compact/""")

    h2(doc, "A.2  Theme used on every ggplot2 figure")
    code_block(doc, """theme_story <- function(base_size = 11) {
  theme_minimal(base_size = base_size) +
    theme(
      plot.title    = element_text(face = "bold", colour = "#0F2C59"),
      plot.subtitle = element_text(colour = "#4A5568"),
      legend.position = "bottom",
      panel.grid.minor = element_blank()
    )
}""")

    para(doc,
         "— End of Week 2 report. All figures were drawn by 02_visualizations.R on 13 August 2026. —",
         size=10, italic=True, color=MUTED, align="center",
         space_before=16, space_after=6)

    doc.save(DOC_PATH)
    print("wrote", DOC_PATH, "bytes", DOC_PATH.stat().st_size)


if __name__ == "__main__":
    build()
