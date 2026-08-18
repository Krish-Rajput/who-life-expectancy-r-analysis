#!/usr/bin/env python3
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "plots"
out.mkdir(parents=True, exist_ok=True)

# Cover
fig, ax = plt.subplots(figsize=(14, 4.2), dpi=140)
fig.patch.set_facecolor("#0F2C59")
ax.set_facecolor("#0F2C59")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")
ax.text(0.035, 0.78, "WEEK 4  ·  COMPREHENSIVE DATA ANALYSIS REPORT",
        color="#C9A227", fontsize=11, fontweight="bold", transform=ax.transAxes)
ax.text(0.035, 0.48, "Four weeks, one question:\nHow long do people live, and what can the data defend?",
        color="white", fontsize=18, fontweight="bold", transform=ax.transAxes, va="center")
ax.text(0.035, 0.16, "WHO Life Expectancy panel  ·  183 countries  ·  2000–2015  ·  Cleaning  ·  Visualization  ·  Prediction",
        color="#B8C4D6", fontsize=10, transform=ax.transAxes)
fig.savefig(out / "00_cover.png", dpi=140, facecolor=fig.get_facecolor(), bbox_inches="tight")
plt.close()

# Four-week arc
fig, ax = plt.subplots(figsize=(11.2, 3.6), dpi=140)
ax.set_xlim(0, 12)
ax.set_ylim(0, 4)
ax.axis("off")
fig.patch.set_facecolor("white")
ax.set_title("The four-week arc", loc="left", fontsize=13, fontweight="bold", color="#0F2C59", pad=6)
boxes = [
    (0.25, 1.15, 2.55, 2.15, "#0F2C59", "Week 1\nClean the rectangle\n2,938 → 2,928 × 59\n0 missing core cells"),
    (3.25, 1.15, 2.55, 2.15, "#0E7C7B", "Week 2\nMake it visible\n18 narrative charts\nThe 12-year gap"),
    (6.25, 1.15, 2.55, 2.15, "#1B4F72", "Week 3\nTest and predict\nCountry hold-out\nTest RMSE 4.16 y"),
    (9.25, 1.15, 2.55, 2.15, "#C9A227", "Week 4\nTell one story\nWhat the three\nweeks jointly defend"),
]
for x, y, w, h, fc, txt in boxes:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                                facecolor=fc, edgecolor="none"))
    tc = "#0F2C59" if fc == "#C9A227" else "white"
    ax.text(x + w/2, y + h/2, txt, ha="center", va="center", color=tc, fontsize=8.4, fontweight="medium")
for x in (2.8, 5.8, 8.8):
    ax.annotate("", xy=(x + 0.45, 2.2), xytext=(x, 2.2),
                arrowprops=dict(arrowstyle="->", color="#4A5568", lw=1.5))
ax.text(0.25, 0.35,
        "Each week answers a question the previous week created. This report is the sentence they form together.",
        fontsize=8.2, color="#4A5568", style="italic")
fig.tight_layout()
fig.savefig(out / "00_arc.png", dpi=140, facecolor="white", bbox_inches="tight")
plt.close()
print("covers written")
