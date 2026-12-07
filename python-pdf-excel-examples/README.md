# Python + PDF + Excel: real-life examples

Five small automation scripts of the kind businesses use every day, plus the sample files they work on.

```bash
pip install -r requirements.txt
python 00_create_sample_files.py   # (re)builds sample_files/
python 01_invoices_pdf_to_excel.py
python 02_excel_sales_to_pdf_report.py
python 03_bank_statement_pdf_to_excel.py
python 04_payslips_excel_to_pdfs.py
python 05_pdf_toolkit.py           # needs 01 and 04 to have run first
```

| # | Real-life scenario | Direction | Libraries | Output |
|---|---|---|---|---|
| 01 | **Accounts payable**: read supplier invoice PDFs and build an invoice register | PDF → Excel | pdfplumber, pandas, openpyxl | `output/invoice_register.xlsx` |
| 02 | **Monthly management report**: KPIs, charts and tables from a sales export | Excel → PDF | pandas, matplotlib, reportlab | `output/sales_report_2026.pdf` |
| 03 | **Bookkeeping**: pull transactions from a multi-page bank statement and sort them into categories | PDF → Excel | pdfplumber, pandas, openpyxl (charts, conditional formatting) | `output/bank_transactions.xlsx` |
| 04 | **HR mail merge**: one personalised payslip PDF per row of an Excel sheet | Excel → many PDFs | pandas, reportlab | `output/payslips/*.pdf` |
| 05 | **PDF chores**: merge with bookmarks, split, "PAID" watermark, AES-256 password, search text | PDF → PDF | pypdf, reportlab | `output/...` |

## Sample files (`sample_files/`)
- `invoices/INV-1001.pdf` … `INV-1005.pdf`: supplier invoices with line items, tax and totals
- `bank_statement.pdf`: a two-page statement with 70 transactions
- `sales_data.xlsx`: 500 orders (date, region, rep, product, qty, price)
- `employees.xlsx`: 6 employees with salary and bonus rate

## Which library for what
- **Read PDF text/tables** → `pdfplumber` (best for tables); `pypdf` for plain text
- **Create PDFs** → `reportlab` (`platypus` for flowing documents, `canvas` for exact layouts)
- **Edit existing PDFs** (merge/split/rotate/watermark/encrypt) → `pypdf`
- **Read and analyse Excel** → `pandas.read_excel`
- **Write and format Excel** (styles, formulas, charts, conditional formatting) → `openpyxl`
- Scanned PDFs (images, not text) need OCR first: `pytesseract` + `pdf2image`
