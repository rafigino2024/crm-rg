"""
REAL-LIFE USE CASE: Accounts-payable automation
------------------------------------------------
The finance team receives dozens of supplier invoices as PDFs every month and
types them into a spreadsheet by hand. This script reads every PDF in a folder,
pulls out the key fields + line items, and writes a formatted Excel workbook:

  Sheet "Summary"    -> one row per invoice (number, supplier, dates, total)
  Sheet "LineItems"  -> every line item from every invoice

Libraries: pdfplumber (read PDF text/tables), pandas + openpyxl (write Excel)
"""
import re
from pathlib import Path

import pandas as pd
import pdfplumber
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill

HERE = Path(__file__).parent
INVOICE_DIR = HERE / "sample_files" / "invoices"
OUT = HERE / "output" / "invoice_register.xlsx"
OUT.parent.mkdir(exist_ok=True)


def money(s: str) -> float:
    return float(s.replace("$", "").replace(",", ""))


def grab(pattern: str, text: str) -> str | None:
    m = re.search(pattern, text)
    return m.group(1).strip() if m else None


summary, lines = [], []
for pdf_path in sorted(INVOICE_DIR.glob("*.pdf")):
    with pdfplumber.open(pdf_path) as pdf:
        page = pdf.pages[0]
        text = page.extract_text()
        table = page.extract_table()  # first table on the page

    inv_no = grab(r"Invoice Number:\s*(\S+)", text)
    summary.append({
        "File": pdf_path.name,
        "InvoiceNo": inv_no,
        "Supplier": text.splitlines()[0],          # first line = supplier name
        "InvoiceDate": grab(r"Invoice Date:\s*(\S+)", text),
        "DueDate": grab(r"Due Date:\s*(\S+)", text),
        "Subtotal": money(grab(r"Subtotal\s+(\$[\d,\.]+)", text)),
        "Tax": money(grab(r"Tax \(8%\)\s+(\$[\d,\.]+)", text)),
        "Total": money(grab(r"TOTAL DUE\s+(\$[\d,\.]+)", text)),
    })

    for desc, qty, unit, amount in table[1:]:      # skip header row
        if desc:                                    # skip subtotal/tax/total rows
            lines.append({"InvoiceNo": inv_no, "Description": desc, "Qty": int(qty),
                          "UnitPrice": money(unit), "Amount": money(amount)})

summary_df = pd.DataFrame(summary)
summary_df[["InvoiceDate", "DueDate"]] = summary_df[["InvoiceDate", "DueDate"]].apply(pd.to_datetime)
lines_df = pd.DataFrame(lines)

# Sanity check: line items must add up to each invoice's subtotal
check = lines_df.groupby("InvoiceNo")["Amount"].sum().round(2)
mismatch = summary_df.set_index("InvoiceNo")["Subtotal"].round(2) != check
print("Validation:", "all invoices reconcile ✔" if not mismatch.any() else f"MISMATCH {list(mismatch[mismatch].index)}")

with pd.ExcelWriter(OUT, engine="openpyxl") as xw:
    summary_df.to_excel(xw, sheet_name="Summary", index=False)
    lines_df.to_excel(xw, sheet_name="LineItems", index=False)

# --- Polish the workbook with openpyxl: header style, number formats, total row, widths
wb = load_workbook(OUT)
for ws in wb.worksheets:
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E79")
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 3
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if ws.cell(1, c.column).value in ("Subtotal", "Tax", "Total", "UnitPrice", "Amount"):
                c.number_format = '"$"#,##0.00'
            if ws.cell(1, c.column).value in ("InvoiceDate", "DueDate"):
                c.number_format = "yyyy-mm-dd"
    ws.freeze_panes = "A2"

ws = wb["Summary"]
last = ws.max_row
ws.cell(last + 1, 1, "TOTAL").font = Font(bold=True)
for col_letter in "FGH":                                    # live Excel formulas
    c = ws[f"{col_letter}{last + 1}"]
    c.value = f"=SUM({col_letter}2:{col_letter}{last})"
    c.font = Font(bold=True)
    c.number_format = '"$"#,##0.00'
wb.save(OUT)

print(summary_df[["InvoiceNo", "Supplier", "Total"]].to_string(index=False))
print(f"\nSaved -> {OUT}")
