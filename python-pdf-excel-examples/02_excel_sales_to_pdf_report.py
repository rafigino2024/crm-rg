"""
REAL-LIFE USE CASE: Monthly management report
---------------------------------------------
Sales exports land in Excel. Every month someone builds pivot tables, copies
charts into a document and exports a PDF for the leadership team. This script
does it in one go:

  1. Reads sample_files/sales_data.xlsx with pandas
  2. Computes KPIs, revenue by region, by product, top sales reps, monthly trend
  3. Draws charts with matplotlib
  4. Builds a multi-section PDF report with reportlab

Libraries: pandas, matplotlib, reportlab
"""
from io import BytesIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).parent
OUT = HERE / "output" / "sales_report_2026.pdf"
OUT.parent.mkdir(exist_ok=True)

# ---- 1. Load & enrich -------------------------------------------------------
df = pd.read_excel(HERE / "sample_files" / "sales_data.xlsx", sheet_name="Orders")
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df["Month"] = pd.to_datetime(df["OrderDate"]).dt.to_period("M").astype(str)

# ---- 2. Analyse -------------------------------------------------------------
kpis = {
    "Total revenue": f"${df['Revenue'].sum():,.0f}",
    "Orders": f"{len(df):,}",
    "Units sold": f"{df['Quantity'].sum():,}",
    "Avg order value": f"${df['Revenue'].mean():,.0f}",
}
by_region = df.groupby("Region")["Revenue"].sum().sort_values(ascending=False)
by_product = df.groupby("Product").agg(Units=("Quantity", "sum"), Revenue=("Revenue", "sum")) \
               .sort_values("Revenue", ascending=False)
top_reps = df.groupby("SalesRep")["Revenue"].sum().nlargest(5)
monthly = df.groupby("Month")["Revenue"].sum()


# ---- 3. Charts (rendered in memory, no temp files) --------------------------
def chart(plot_fn, w=170, h=70):
    fig, ax = plt.subplots(figsize=(w / 25.4, h / 25.4), dpi=150)
    plot_fn(ax)
    ax.spines[["top", "right"]].set_visible(False)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v/1000:,.0f}k")
    fig.tight_layout()
    buf = BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return Image(buf, width=w * mm, height=h * mm)


trend_img = chart(lambda ax: (ax.plot(monthly.index, monthly.values, marker="o", color="#1f4e79"),
                              ax.set_title("Monthly revenue"), ax.tick_params(axis="x", rotation=45)))
region_img = chart(lambda ax: (ax.bar(by_region.index, by_region.values, color="#2e75b6"),
                               ax.set_title("Revenue by region")), h=60)

# ---- 4. Build PDF -----------------------------------------------------------
styles = getSampleStyleSheet()


def styled_table(data, col_widths=None):
    t = Table(data, colWidths=col_widths, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef3f8")]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ]))
    return t


story = [
    Paragraph("Sales Performance Report – 2026 YTD", styles["Title"]),
    Paragraph(f"Source: sales_data.xlsx · {len(df)} orders · "
              f"{df['OrderDate'].min():%b %d} – {df['OrderDate'].max():%b %d, %Y}", styles["Normal"]),
    Spacer(1, 6 * mm),
    styled_table([list(kpis.keys()), list(kpis.values())], [42 * mm] * 4),
    Spacer(1, 6 * mm),
    trend_img,
    Spacer(1, 4 * mm),
    region_img,
    Spacer(1, 6 * mm),
    Paragraph("Revenue by product", styles["Heading2"]),
    styled_table([["Product", "Units", "Revenue"]] +
                 [[p, f"{r.Units:,}", f"${r.Revenue:,.0f}"] for p, r in by_product.iterrows()],
                 [60 * mm, 30 * mm, 40 * mm]),
    Spacer(1, 6 * mm),
    Paragraph("Top 5 sales reps", styles["Heading2"]),
    styled_table([["Rep", "Revenue"]] + [[n, f"${v:,.0f}"] for n, v in top_reps.items()],
                 [60 * mm, 40 * mm]),
]


def footer(canvas, doc):
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(200 * mm, 10 * mm, f"Page {doc.page}  ·  Confidential")


SimpleDocTemplate(str(OUT), pagesize=A4, topMargin=15 * mm).build(story, onFirstPage=footer, onLaterPages=footer)
print(pd.Series(kpis).to_string())
print(f"\nSaved -> {OUT}")
