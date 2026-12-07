"""
REAL-LIFE USE CASE: Expense categorisation from a bank statement
----------------------------------------------------------------
Banks often only give you a PDF statement. Bookkeepers need the transactions
in Excel, categorised, with a monthly summary. This script:

  1. Extracts the transaction table from EVERY page of the PDF (pdfplumber)
  2. Auto-categorises each line with simple keyword rules
  3. Writes an Excel workbook with:
       - "Transactions": highlighted debits/credits, auto-filter, frozen header
       - "Summary": a pivot by category x month (built with pandas)
       - a native Excel bar chart (openpyxl) of spend by category
"""
from pathlib import Path

import pandas as pd
import pdfplumber
from openpyxl import load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill

HERE = Path(__file__).parent
OUT = HERE / "output" / "bank_transactions.xlsx"
OUT.parent.mkdir(exist_ok=True)

# ---- 1. Extract table rows from all pages ----------------------------------
rows = []
with pdfplumber.open(HERE / "sample_files" / "bank_statement.pdf") as pdf:
    for page in pdf.pages:
        for table in page.extract_tables():
            for r in table:
                if r[0] != "Date":                 # header repeats on every page
                    rows.append(r)
print(f"Extracted {len(rows)} transactions from {len(pdf.pages)} pages")

df = pd.DataFrame(rows, columns=["Date", "Description", "Amount", "Balance"])
df["Date"] = pd.to_datetime(df["Date"])
for col in ("Amount", "Balance"):
    df[col] = df[col].str.replace(",", "").astype(float)

# ---- 2. Categorise ---------------------------------------------------------
RULES = {
    "Income": ["payroll", "client payment"],
    "Rent": ["rent"],
    "Software/Cloud": ["aws", "google workspace"],
    "Utilities": ["electric"],
    "Travel": ["uber", "shell"],
    "Meals": ["starbucks"],
    "Office": ["office depot"],
    "Bank fees": ["bank fee"],
}


def categorise(desc: str) -> str:
    d = desc.lower()
    return next((cat for cat, kws in RULES.items() if any(k in d for k in kws)), "Uncategorised")


df["Category"] = df["Description"].map(categorise)
df["Month"] = df["Date"].dt.strftime("%Y-%m")

pivot = df.pivot_table(index="Category", columns="Month", values="Amount", aggfunc="sum", fill_value=0)
pivot.columns.name = None
pivot["Total"] = pivot.sum(axis=1)
pivot = pivot.sort_values("Total")

# ---- 3. Write & format Excel -----------------------------------------------
with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    df.drop(columns="Month").to_excel(xw, sheet_name="Transactions", index=False)
    pivot.round(2).to_excel(xw, sheet_name="Summary")

wb = load_workbook(OUT)
header_fill = PatternFill("solid", fgColor="004D40")

ws = wb["Transactions"]
n = ws.max_row
for c in ws[1]:
    c.font, c.fill = Font(bold=True, color="FFFFFF"), header_fill
for row in ws.iter_rows(min_row=2):
    row[0].number_format = "yyyy-mm-dd"
    row[2].number_format = row[3].number_format = "#,##0.00;[Red]-#,##0.00"
ws.conditional_formatting.add(f"C2:C{n}", CellIsRule(operator="greaterThan", formula=["0"],
                              fill=PatternFill("solid", fgColor="C8E6C9")))
ws.auto_filter.ref = ws.dimensions
ws.freeze_panes = "A2"
for col, w in zip("ABCDE", (12, 30, 12, 12, 16)):
    ws.column_dimensions[col].width = w

ws = wb["Summary"]
for c in ws[1]:
    c.font, c.fill = Font(bold=True, color="FFFFFF"), header_fill
ws.column_dimensions["A"].width = 18
for row in ws.iter_rows(min_row=2, min_col=2):
    for c in row:
        c.number_format = "#,##0.00;[Red]-#,##0.00"

# Native Excel chart: spend (negative totals) by category
chart = BarChart()
chart.type = "bar"
chart.title = "Net amount by category"
total_col = ws.max_column
chart.add_data(Reference(ws, min_col=total_col, min_row=1, max_row=ws.max_row), titles_from_data=True)
chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=ws.max_row))
chart.height, chart.width = 9, 16
ws.add_chart(chart, f"A{ws.max_row + 3}")
wb.save(OUT)

print(pivot[["Total"]].to_string())
print(f"\nSaved -> {OUT}")
