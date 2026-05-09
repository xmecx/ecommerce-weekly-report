import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fpdf import FPDF
from datetime import datetime
import os

## Load data
orders = pd.read_csv("data/olist_orders_dataset.csv", parse_dates=["order_purchase_timestamp"])
items = pd.read_csv("data/olist_order_items_dataset.csv")
products = pd.read_csv("data/olist_products_dataset.csv")

## Merge datasets
df = orders.merge(items, on="order_id").merge(products, on="product_id")

## Keep only delivered orders
df = df[df["order_status"] == "delivered"]

## Add week column and revenue
df["week"] = df["order_purchase_timestamp"].dt.to_period("W")
df["revenue"] = df["price"] + df["freight_value"]

## Pick current and previous week
weeks = sorted(df["week"].unique())
current_week = weeks[-2]
prev_week = weeks[-3]

curr = df[df["week"] == current_week]
prev = df[df["week"] == prev_week]

## Calculate KPIs
def get_kpis(d):
    return {
        "revenue": d["revenue"].sum(),
        "orders": d["order_id"].nunique(),
        "aov": d["revenue"].sum() / d["order_id"].nunique() if d["order_id"].nunique() > 0 else 0,
    }

ck = get_kpis(curr)
pk = get_kpis(prev)

def pct_change(a, b):
    if b == 0:
        return 0
    return (a - b) / b * 100

## Top 5 categories by revenue
top5 = curr.groupby("product_category_name")["revenue"].sum().sort_values(ascending=False).head(5)

## Daily revenue for current week
daily = curr.groupby(curr["order_purchase_timestamp"].dt.date)["revenue"].sum()

## Create output folder for charts
os.makedirs("output", exist_ok=True)

## Colors
DARK_BG = "#0D1117"
BLUE = "#378ADD"
GRAY = "#6B8FAF"
WHITE = "#FFFFFF"

## Chart 1 — Daily revenue
fig, ax = plt.subplots(figsize=(10, 3.5))
fig.patch.set_facecolor(DARK_BG)
ax.set_facecolor(DARK_BG)

ax.fill_between(range(len(daily)), daily.values, alpha=0.25, color=BLUE)
ax.plot(range(len(daily)), daily.values, color=BLUE, linewidth=2.5, marker='o', markersize=5)

ax.set_xticks(range(len(daily)))
ax.set_xticklabels([str(d) for d in daily.index], rotation=30, fontsize=8, color=GRAY)
ax.tick_params(colors=GRAY)
ax.spines['bottom'].set_color("#1E2A3A")
ax.spines['left'].set_color("#1E2A3A")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.set_ylabel("Revenue (R$)", color=GRAY, fontsize=9)
ax.set_title("Daily Revenue This Week", color=WHITE, fontsize=11, pad=10)

plt.tight_layout()
plt.savefig("output/daily_revenue.png", dpi=150, facecolor=DARK_BG)
plt.close()

## Chart 2 — Top 5 categories
TEAL = "#1D9E75"

fig, ax = plt.subplots(figsize=(10, 3.5))
fig.patch.set_facecolor(DARK_BG)
ax.set_facecolor(DARK_BG)

colors = [BLUE, TEAL, "#7F77DD", "#5AACF0", "#AFA9EC"]
bars = ax.barh(top5.index[::-1], top5.values[::-1], color=colors, height=0.55)

ax.spines['bottom'].set_color("#1E2A3A")
ax.spines['left'].set_color("#1E2A3A")
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.tick_params(colors=GRAY, labelsize=8)

for bar, val in zip(bars, top5.values[::-1]):
    ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height()/2,
            f"R$ {val:,.0f}", va='center', color=WHITE, fontsize=8)

ax.set_title("Top 5 Categories by Revenue", color=WHITE, fontsize=11, pad=10)

plt.tight_layout()
plt.savefig("output/top_categories.png", dpi=150, facecolor=DARK_BG)
plt.close()

## PDF Report Generation
class ReportPDF(FPDF):
    def header(self):
        self.set_fill_color(8, 12, 18)
        self.rect(0, 0, 210, 30, 'F')
        self.set_y(8)
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, "E-Commerce Weekly Report", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(107, 143, 175)
        self.cell(0, 6, f"Week: {current_week}  |  Generated: {datetime.now().strftime('%Y-%m-%d')}", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def footer(self):
        self.set_y(-12)
        self.set_fill_color(8, 12, 18)
        self.rect(0, self.get_y(), 210, 15, 'F')
        self.set_font("Helvetica", "", 8)
        self.set_text_color(42, 74, 106)
        self.cell(0, 10, "Automated E-Commerce Report  |  Powered by Python", align="C")

pdf = ReportPDF()
pdf.add_page()
pdf.set_auto_page_break(auto=True, margin=15)

## KPI section title
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(29, 158, 117)
pdf.cell(0, 8, "Weekly KPIs", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(29, 158, 117)
pdf.set_line_width(0.5)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)

## KPI card function
def kpi_card(x, y, label, value, change, color):
    r, g, b = color
    pdf.set_fill_color(15, 27, 40)
    pdf.set_draw_color(r, g, b)
    pdf.set_line_width(0.3)
    pdf.rect(x, y, 58, 28, 'FD')
    pdf.set_fill_color(r, g, b)
    pdf.rect(x, y, 2, 28, 'F')
    pdf.set_xy(x+4, y+4)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(107, 143, 175)
    pdf.cell(52, 4, label.upper())
    pdf.set_xy(x+4, y+10)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(52, 7, value)
    arrow = "+" if change >= 0 else ""
    chg_color = (29, 158, 117) if change >= 0 else (220, 80, 80)
    pdf.set_xy(x+4, y+20)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*chg_color)
    pdf.cell(52, 4, f"{arrow}{change:.1f}% vs prev week")

## Draw KPI cards
y0 = pdf.get_y()
kpi_card(10,  y0, "Total Revenue",   f"R$ {ck['revenue']:,.0f}", pct_change(ck['revenue'], pk['revenue']), (55, 138, 221))
kpi_card(72,  y0, "Orders",          f"{ck['orders']:,}",        pct_change(ck['orders'],  pk['orders']),  (29, 158, 117))
kpi_card(134, y0, "Avg Order Value", f"R$ {ck['aov']:,.2f}",     pct_change(ck['aov'],     pk['aov']),     (127, 119, 221))

pdf.set_y(y0 + 35)

## Daily revenue chart
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(29, 158, 117)
pdf.cell(0, 8, "Daily Revenue Trend", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(29, 158, 117)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)
pdf.image("output/daily_revenue.png", x=10, w=190)
pdf.ln(4)

## Top categories chart
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(29, 158, 117)
pdf.cell(0, 8, "Top 5 Categories by Revenue", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(29, 158, 117)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)
pdf.image("output/top_categories.png", x=10, w=190)
pdf.ln(4)

## Table header
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(29, 158, 117)
pdf.cell(0, 8, "Top Categories Breakdown", new_x="LMARGIN", new_y="NEXT")
pdf.set_draw_color(29, 158, 117)
pdf.line(10, pdf.get_y(), 200, pdf.get_y())
pdf.ln(3)

## Table rows
row_colors = [(55,138,221),(29,158,117),(127,119,221),(90,172,240),(175,169,236)]
total_rev = top5.sum()

pdf.set_fill_color(15, 27, 40)
pdf.set_text_color(107, 143, 175)
pdf.set_font("Helvetica", "B", 8)
pdf.cell(10, 7, "#", fill=True)
pdf.cell(110, 7, "Category", fill=True)
pdf.cell(40, 7, "Revenue (R$)", fill=True, align="R")
pdf.cell(30, 7, "Share", fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

## Table rows
row_colors = [(55,138,221),(29,158,117),(127,119,221),(90,172,240),(175,169,236)]
total_rev = top5.sum()

for i, (cat, rev) in enumerate(top5.items()):
    r, g, b = row_colors[i]
    pdf.set_fill_color(10, 20, 30) if i % 2 == 0 else pdf.set_fill_color(12, 24, 36)
    pdf.set_text_color(r, g, b)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(10, 7, str(i+1), fill=True)
    pdf.set_text_color(220, 220, 220)
    pdf.set_font("Helvetica", "", 8)
    cat_clean = cat.replace("_", " ").title() if isinstance(cat, str) else "N/A"
    pdf.cell(110, 7, cat_clean, fill=True)
    pdf.cell(40, 7, f"{rev:,.2f}", fill=True, align="R")
    pdf.cell(30, 7, f"{rev/total_rev*100:.1f}%", fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

## Save PDF
pdf.output("output/weekly_report.pdf")