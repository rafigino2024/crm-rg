"""
REAL-LIFE USE CASE: Bulk document generation ("mail merge" to PDF)
------------------------------------------------------------------
HR keeps employee data in Excel and needs a personalised PDF payslip for each
person every month. This script reads employees.xlsx and produces:

  output/payslips/E001_Alice_Johnson.pdf ... (one file per employee)

The same pattern works for certificates, offer letters, invoices to clients,
shipping labels, etc.
"""
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

HERE = Path(__file__).parent
OUT_DIR = HERE / "output" / "payslips"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PERIOD = "November 2026"

emps = pd.read_excel(HERE / "sample_files" / "employees.xlsx")

for e in emps.itertuples():
    gross = e.AnnualSalary / 12
    bonus = gross * e.BonusRate
    tax = (gross + bonus) * 0.22
    pension = gross * 0.05
    net = gross + bonus - tax - pension

    path = OUT_DIR / f"{e.EmployeeID}_{e.Name.replace(' ', '_')}.pdf"
    c = canvas.Canvas(str(path), pagesize=A5)
    W, H = A5

    c.setFillColor(colors.HexColor("#1f4e79"))
    c.rect(0, H - 25 * mm, W, 25 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(12 * mm, H - 15 * mm, "RG Consulting LLC — Payslip")
    c.setFont("Helvetica", 10)
    c.drawString(12 * mm, H - 21 * mm, f"Pay period: {PERIOD}")

    c.setFillColor(colors.black)
    y = H - 38 * mm
    for label, value in [("Employee", e.Name), ("ID", e.EmployeeID),
                         ("Department", e.Department), ("Email", e.Email)]:
        c.setFont("Helvetica-Bold", 10); c.drawString(12 * mm, y, label)
        c.setFont("Helvetica", 10);      c.drawString(45 * mm, y, str(value))
        y -= 6 * mm

    y -= 4 * mm
    c.line(12 * mm, y + 3 * mm, W - 12 * mm, y + 3 * mm)
    for label, amount in [("Base salary", gross), ("Bonus", bonus),
                          ("Income tax (22%)", -tax), ("Pension (5%)", -pension)]:
        c.drawString(12 * mm, y - 4 * mm, label)
        c.drawRightString(W - 12 * mm, y - 4 * mm, f"{'-' if amount < 0 else ''}${abs(amount):,.2f}")
        y -= 7 * mm
    c.line(12 * mm, y, W - 12 * mm, y)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(12 * mm, y - 8 * mm, "NET PAY")
    c.drawRightString(W - 12 * mm, y - 8 * mm, f"${net:,.2f}")

    c.setFont("Helvetica-Oblique", 7)
    c.drawString(12 * mm, 10 * mm, "This is a computer-generated document. No signature required.")
    c.save()
    print(f"  {path.name:30s} net ${net:>10,.2f}")

print(f"\n{len(emps)} payslips saved -> {OUT_DIR}")
