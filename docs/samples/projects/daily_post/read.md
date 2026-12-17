# Excel Dashboards Analysis

This document describes the workbook analysis workflow for the Excel dashboard file stored in this repository.

## File
- Workbook: `excel_dashboards.xlsx`
- Repository: `reddygautam98/daily_post`

## Objective
The goal is to inspect the dashboard workbook programmatically, extract each sheet into CSV format, evaluate data quality, and summarize the key statistics for further reporting or dashboard building.

## Analysis approach
The workbook is analyzed using Python with the following libraries:
- `pandas`
- `numpy`
- `matplotlib`
- `seaborn`
- `openpyxl`

The analysis includes:
- Loading all sheets in the workbook
- Exporting sheet data to CSV files
- Checking column names and row counts
- Identifying missing values and percentages
- Generating numeric summaries
- Creating histograms for numeric fields
- Producing correlation heatmaps for numeric data
- Writing a summary report in Markdown

## Script
A reusable Python script is available at:
- `analysis.py`

Run it with:

```bash
python analysis.py --input excel_dashboards.xlsx --outdir analysis_outputs
```

This produces:
- one CSV per worksheet
- missing-value summaries
- histogram charts for numeric columns
- correlation visualizations
- `analysis_summary.md`

## Notes
This repository currently contains the Excel workbook and the analysis script. The generated outputs can be used to validate the quality of the data before building further dashboard views or reporting summaries.

## Recommended next steps
1. Review each sheet for schema consistency.
2. Check missing or null values in key metrics.
3. Confirm numeric columns are valid for visualizations.
4. Use the generated charts to identify trends and anomalies.
5. If needed, clean the data before building the final dashboard presentation.
