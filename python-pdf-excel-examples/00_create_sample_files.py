"""
Generates realistic sample files used by the examples:

  sample_files/invoices/INV-1001.pdf ... INV-1005.pdf   (supplier invoices)
  sample_files/bank_statement.pdf                        (multi-page table)
  sample_files/sales_data.xlsx                           (500 order rows)
  sample_files/employees.xlsx                            (payroll data)

Run:  python 00_create_sample_files.py
"""
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

random.seed(42)
BASE = Path(__file__).parent / "sample_files"
(BASE / "invoices").mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()

# --------------------------------------------------------------------------
# 1) Supplier invoices (PDF)
# --------------------------------------------------------------------------
SUPPLIERS = [
    ("Northwind Office Supplies", "12 King St, Boston MA"),
    ("Acme Cloud Hosting", "500 Market St, San Francisco CA"),
    ("Blue Ridge Catering", "88 Main Ave, Denver CO"),
    ("Summit IT Services", "2200 Lake Rd, Chicago IL"),
    ("Greenleaf Cleaning Co.", "7 Elm Way, Austin TX"),
]
CATALOG = {
    "Printer paper (box)": 32.50, "Toner cartridge": 89.99, "Cloud VM (monthly)": 240.00,
    "Backup storage 1TB": 45.00, "Lunch buffet (per person)": 18.75, "Coffee service": 120.00,
    "Laptop repair": 150.00, "Network audit (hour)": 95.00, "Office cleaning (visit)": 210.00,
    "Window cleaning": 175.00,
}

for i, (supplier, address) in enumerate(SUPPLIERS):
    inv_no = f"INV-{1001 + i}"
    inv_date = date(2026, 11, 1) + timedelta(days=i * 4)
    items = random.sample(list(CATALOG.items()), k=random.randint(2, 4))
    rows = [["Description", "Qty", "Unit price", "Amount"]]
    subtotal = 0
    for desc, price in items:
        qty = random.randint(1, 12)
        amount = qty * price
        subtotal += amount
        rows.append([desc, str(qty), f"${price:,.2f}", f"${amount:,.2f}"])
    tax = round(subtotal * 0.08, 2)
    total = subtotal + tax
    rows += [["", "", "Subtotal", f"${subtotal:,.2f}"],
             ["", "", "Tax (8%)", f"${tax:,.2f}"],
             ["", "", "TOTAL DUE", f"${total:,.2f}"]]

    doc = SimpleDocTemplate(str(BASE / "invoices" / f"{inv_no}.pdf"), pagesize=A4)
    table = Table(rows, colWidths=[90 * mm, 20 * mm, 30 * mm, 30 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, len(items)), 0.5, colors.grey),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("FONTNAME", (2, -1), (-1, -1), "Helvetica-Bold"),
    ]))
    doc.build([
        Paragraph(f"<b>{supplier}</b><br/>{address}", styles["Normal"]),
        Spacer(1, 10 * mm),
        Paragraph("INVOICE", styles["Title"]),
        Paragraph(f"Invoice Number: {inv_no}", styles["Normal"]),
        Paragraph(f"Invoice Date: {inv_date:%Y-%m-%d}", styles["Normal"]),
        Paragraph(f"Due Date: {inv_date + timedelta(days=30):%Y-%m-%d}", styles["Normal"]),
        Paragraph("Bill To: RG Consulting LLC, 45 Harbor Dr, Miami FL", styles["Normal"]),
        Spacer(1, 8 * mm),
        table,
        Spacer(1, 8 * mm),
        Paragraph("Payment terms: Net 30. Thank you for your business!", styles["Italic"]),
    ])

# --------------------------------------------------------------------------
# 2) Bank statement (multi-page PDF with a table)
# --------------------------------------------------------------------------
payees = [("Payroll deposit", 5200), ("Rent - Harbor Properties", -2400), ("AWS", -312.44),
          ("Starbucks", -6.85), ("Client payment - Globex", 3750), ("Electric utility", -184.20),
          ("Uber", -23.40), ("Office Depot", -96.12), ("Client payment - Initech", 1980),
          ("Google Workspace", -72.00), ("Bank fee", -15.00), ("Shell gas", -54.30)]
balance = 10_000.00
stmt = [["Date", "Description", "Amount", "Balance"]]
d = date(2026, 10, 1)
for _ in range(70):
    d += timedelta(days=random.choice([0, 0, 1, 1, 2]))
    desc, amt = random.choice(payees)
    amt = round(amt * random.uniform(0.9, 1.1), 2) if abs(amt) > 50 else amt
    balance += amt
    stmt.append([d.strftime("%Y-%m-%d"), desc, f"{amt:,.2f}", f"{balance:,.2f}"])

doc = SimpleDocTemplate(str(BASE / "bank_statement.pdf"), pagesize=A4)
t = Table(stmt, repeatRows=1, colWidths=[30 * mm, 80 * mm, 30 * mm, 30 * mm])
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#004d40")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
    ("FONTSIZE", (0, 0), (-1, -1), 9),
]))
doc.build([
    Paragraph("First Coastal Bank - Account Statement", styles["Title"]),
    Paragraph("Account: ****4821 &nbsp; Period: 2026-10-01 to 2026-12-01 &nbsp; Opening balance: 10,000.00",
              styles["Normal"]),
    Spacer(1, 6 * mm),
    t,
])

# --------------------------------------------------------------------------
# 3) Sales data (Excel)
# --------------------------------------------------------------------------
regions = ["North", "South", "East", "West"]
products = {"Laptop": 1150, "Monitor": 260, "Keyboard": 45, "Mouse": 25, "Headset": 85, "Dock": 190}
reps = ["Alice", "Bob", "Carmen", "Deepak", "Elena", "Farid", "Grace", "Hiro"]
orders = []
for n in range(500):
    p = random.choice(list(products))
    orders.append({
        "OrderID": 50000 + n,
        "OrderDate": date(2026, 1, 1) + timedelta(days=random.randint(0, 333)),
        "Region": random.choice(regions),
        "SalesRep": random.choice(reps),
        "Product": p,
        "Quantity": random.randint(1, 20),
        "UnitPrice": products[p],
    })
sales = pd.DataFrame(orders).sort_values("OrderDate")
sales.to_excel(BASE / "sales_data.xlsx", index=False, sheet_name="Orders")

# --------------------------------------------------------------------------
# 4) Employees / payroll (Excel)
# --------------------------------------------------------------------------
emps = pd.DataFrame([
    ("E001", "Alice Johnson", "Sales", 72000, 0.05),
    ("E002", "Bob Smith", "Engineering", 98000, 0.00),
    ("E003", "Carmen Diaz", "Sales", 68000, 0.07),
    ("E004", "Deepak Rao", "Finance", 81000, 0.00),
    ("E005", "Elena Petrova", "Engineering", 105000, 0.00),
    ("E006", "Farid Haddad", "Support", 54000, 0.02),
], columns=["EmployeeID", "Name", "Department", "AnnualSalary", "BonusRate"])
emps["Email"] = emps["Name"].str.lower().str.replace(" ", ".") + "@example.com"
emps.to_excel(BASE / "employees.xlsx", index=False, sheet_name="Employees")

print("Sample files written to", BASE.resolve())
for f in sorted(BASE.rglob("*.*")):
    print("  ", f.relative_to(BASE))
