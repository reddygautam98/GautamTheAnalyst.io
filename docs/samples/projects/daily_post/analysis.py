"""
analysis.py

Exploratory Data Analysis script for excel_dashboards.xlsx

Usage:
    python analysis.py --input excel_dashboards.xlsx --outdir analysis_outputs

What it does:
- Reads all sheets from the provided Excel workbook.
- For each sheet: saves a CSV copy, prints basic info, computes summary statistics,
  missing values table, and top correlations for numeric columns.
- Generates histograms for numeric columns and a correlation heatmap when possible.
- Writes a markdown report analysis_summary.md in the output directory with
  per-sheet summaries and links to generated plots and CSVs.

Dependencies:
- pandas
- numpy
- matplotlib
- seaborn

"""

import argparse
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from textwrap import dedent


def safe_mkdir(path):
    os.makedirs(path, exist_ok=True)


def summarize_df(df: pd.DataFrame):
    summary = {}
    summary['shape'] = df.shape
    summary['columns'] = list(df.columns)
    # dtypes
    summary['dtypes'] = df.dtypes.astype(str).to_dict()
    # missing values
    missing = df.isnull().sum()
    missing_pct = (missing / len(df)).round(4)
    missing_table = pd.DataFrame({'missing_count': missing, 'missing_pct': missing_pct})
    summary['missing_table'] = missing_table
    # numeric summary
    numeric = df.select_dtypes(include=[np.number])
    if not numeric.empty:
        summary['numeric_describe'] = numeric.describe().T
        # correlations
        corr = numeric.corr()
        summary['correlation'] = corr
    else:
        summary['numeric_describe'] = pd.DataFrame()
        summary['correlation'] = pd.DataFrame()
    return summary


def plot_numeric_histograms(df: pd.DataFrame, outdir: str, sheet_name: str):
    numeric = df.select_dtypes(include=[np.number])
    plots = []
    if numeric.empty:
        return plots
    for col in numeric.columns:
        plt.figure(figsize=(6,4))
        sns.histplot(numeric[col].dropna(), kde=False)
        plt.title(f"{sheet_name} - {col} distribution")
        fn = os.path.join(outdir, f"{sheet_name}__hist__{col}.png")
        plt.tight_layout()
        plt.savefig(fn)
        plt.close()
        plots.append(fn)
    return plots


def plot_correlation_heatmap(corr: pd.DataFrame, outdir: str, sheet_name: str):
    if corr.empty or corr.shape[0] < 2:
        return None
    plt.figure(figsize=(8,6))
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='coolwarm')
    plt.title(f"{sheet_name} - Correlation heatmap")
    fn = os.path.join(outdir, f"{sheet_name}__corr_heatmap.png")
    plt.tight_layout()
    plt.savefig(fn)
    plt.close()
    return fn


def write_markdown_report(report_path: str, workbook_name: str, per_sheet_reports: dict):
    lines = [f"# Analysis summary for {workbook_name}\n"]
    for sheet, r in per_sheet_reports.items():
        lines.append(f"## Sheet: {sheet}\n")
        lines.append(f"- Shape: `{r['shape'][0]}` rows × `{r['shape'][1]}` columns\n")
        lines.append(f"- Columns: {', '.join(r['columns'][:20])}{'...' if len(r['columns'])>20 else ''}\n")
        lines.append(f"- Missing values (top 10):\n")
        mv = r['missing_table']
        if mv is not None and not mv.empty:
            lines.append("\n|column|missing_count|missing_pct|\n|---:|---:|---:|\n")
            for col, row in mv.sort_values('missing_count', ascending=False).head(10).iterrows():
                lines.append(f"|{col}|{int(row['missing_count'])}|{row['missing_pct']}|\n")
        else:
            lines.append("No missing values detected.\n")

        if r.get('numeric_describe') is not None and not r['numeric_describe'].empty:
            lines.append("\nNumeric summary (first 10 rows of describe):\n")
            lines.append("\n```\n")
            lines.append(r['numeric_describe'].head(10).to_markdown())
            lines.append("\n```\n")
        if r.get('csv_path'):
            lines.append(f"- CSV copy: `{r['csv_path']}`\n")
        if r.get('plots'):
            lines.append("- Plots:\n")
            for p in r['plots']:
                lines.append(f"  - `{p}`\n")
        if r.get('corr_plot'):
            lines.append(f"- Correlation heatmap: `{r['corr_plot']}`\n")
        lines.append('\n---\n')

    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def analyze_workbook(path: str, outdir: str):
    safe_mkdir(outdir)
    xls = pd.ExcelFile(path)
    sheet_names = xls.sheet_names
    per_sheet_reports = {}
    for sheet in sheet_names:
        try:
            df = pd.read_excel(xls, sheet_name=sheet)
        except Exception as e:
            per_sheet_reports[sheet] = {
                'error': str(e)
            }
            continue
        csv_fn = os.path.join(outdir, f"{sheet}.csv")
        df.to_csv(csv_fn, index=False)
        summary = summarize_df(df)
        plots = plot_numeric_histograms(df, outdir, sheet)
        corr_plot = None
        if not summary['correlation'].empty:
            corr_plot = plot_correlation_heatmap(summary['correlation'], outdir, sheet)
        # Save intermediate tables
        missing_table = summary['missing_table']
        missing_table_fn = os.path.join(outdir, f"{sheet}__missing.csv")
        missing_table.to_csv(missing_table_fn)

        per_sheet_reports[sheet] = {
            'shape': summary['shape'],
            'columns': summary['columns'],
            'dtypes': summary['dtypes'],
            'missing_table': missing_table,
            'numeric_describe': summary['numeric_describe'],
            'correlation': summary['correlation'],
            'csv_path': csv_fn,
            'missing_csv': missing_table_fn,
            'plots': plots,
            'corr_plot': corr_plot
        }

    report_path = os.path.join(outdir, 'analysis_summary.md')
    write_markdown_report(report_path, os.path.basename(path), per_sheet_reports)
    print(f"Analysis complete. Summary written to: {report_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Explore an Excel workbook and generate summary outputs.')
    parser.add_argument('--input', '-i', required=True, help='Path to the Excel workbook (xlsx).')
    parser.add_argument('--outdir', '-o', default='analysis_outputs', help='Output directory for CSVs, plots, and summary.')
    args = parser.parse_args()
    analyze_workbook(args.input, args.outdir)
