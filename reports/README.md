# Reports

The four internship Word deliverables, each under the 2,048 KB limit.

| File | Week | Size (approx.) |
|---|---|---|
| [Week1_Data_Cleaning_Preliminary_Analysis_WHO_Life_Expectancy.docx](Week1_Data_Cleaning_Preliminary_Analysis_WHO_Life_Expectancy.docx) | Cleaning + EDA | 1.3 MB |
| [Week2_Data_Visualization_Insight_Communication_R.docx](Week2_Data_Visualization_Insight_Communication_R.docx) | Visual essay | 713 KB |
| [Week3_Statistical_Analysis_Predictive_Modeling_R.docx](Week3_Statistical_Analysis_Predictive_Modeling_R.docx) | Tests + models | 600 KB |
| [Week4_Comprehensive_Data_Analysis_Report_WHO_Life_Expectancy.docx](Week4_Comprehensive_Data_Analysis_Report_WHO_Life_Expectancy.docx) | Capstone | 711 KB |

Paste-ready submission blurbs for the internship form live in
[`descriptions/`](descriptions/).

Rebuild any report after regenerating its plots:

```bash
python3 week1_r_analysis/scripts/build_docx.py
python3 week2_viz/scripts/build_week2_docx.py
python3 week3_model/scripts/build_week3_docx.py
python3 week4_capstone/scripts/build_week4_docx.py
```

The builders write into this folder. They read compressed figures from
each week’s `plots_compact/` directory so the `.docx` stays under 2 MB.
