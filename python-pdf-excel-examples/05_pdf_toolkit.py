"""
REAL-LIFE USE CASE: Everyday PDF chores (no Adobe Acrobat needed)
-----------------------------------------------------------------
  a) Merge all payslips into one file with bookmarks (for the archive)
  b) Split a multi-page bank statement into single pages
  c) Stamp a "PAID" watermark on every invoice
  d) Password-protect the merged payslips before emailing them
  e) Read metadata / page count / search for text

Library: pypdf  (+ reportlab to draw the watermark)
Run 00, 01 and 04 first so the input files exist.
"""
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

HERE = Path(__file__).parent
SAMPLES, OUT = HERE / "sample_files", HERE / "output"
OUT.mkdir(exist_ok=True)

# a) Merge with bookmarks ------------------------------------------------------
writer = PdfWriter()
for pdf in sorted((OUT / "payslips").glob("*.pdf")):
    writer.append(str(pdf), outline_item=pdf.stem.replace("_", " "))
writer.write(OUT / "all_payslips.pdf")
print(f"a) merged {len(writer.pages)} payslips -> all_payslips.pdf")

# b) Split ---------------------------------------------------------------------
split_dir = OUT / "statement_pages"
split_dir.mkdir(exist_ok=True)
reader = PdfReader(SAMPLES / "bank_statement.pdf")
for i, page in enumerate(reader.pages, 1):
    w = PdfWriter()
    w.add_page(page)
    w.write(split_dir / f"statement_page_{i}.pdf")
print(f"b) split bank_statement.pdf into {len(reader.pages)} files -> statement_pages/")

# c) Watermark -----------------------------------------------------------------
buf = BytesIO()
c = canvas.Canvas(buf, pagesize=A4)
c.setFont("Helvetica-Bold", 110)
c.setFillColor(colors.Color(0.1, 0.6, 0.2, alpha=0.25))
c.translate(300, 420)
c.rotate(35)
c.drawCentredString(0, 0, "PAID")
c.save()
stamp = PdfReader(buf).pages[0]

paid_dir = OUT / "invoices_paid"
paid_dir.mkdir(exist_ok=True)
for inv in sorted((SAMPLES / "invoices").glob("*.pdf")):
    w = PdfWriter(clone_from=str(inv))
    for page in w.pages:
        page.merge_page(stamp)
    w.write(paid_dir / inv.name)
print(f"c) stamped PAID on invoices -> invoices_paid/")

# d) Encrypt -------------------------------------------------------------------
w = PdfWriter(clone_from=str(OUT / "all_payslips.pdf"))
w.encrypt(user_password="Nov2026!", algorithm="AES-256")
w.write(OUT / "all_payslips_protected.pdf")
print("d) encrypted copy -> all_payslips_protected.pdf (password: Nov2026!)")

# e) Inspect & search ----------------------------------------------------------
r = PdfReader(SAMPLES / "bank_statement.pdf")
hits = [(i + 1, line) for i, p in enumerate(r.pages)
        for line in p.extract_text(extraction_mode="layout").splitlines() if "AWS" in line]
print(f"e) bank_statement.pdf: {len(r.pages)} pages, producer={r.metadata.producer!r}")
print(f"   found {len(hits)} 'AWS' charges, e.g. page {hits[0][0]}: {' '.join(hits[0][1].split())}")
