# E-Commerce Weekly Report Generator

Automated weekly PDF report generator for e-commerce sales data built with Python.

## What it does

Reads raw sales data and generates a professional PDF report with:
- Weekly KPIs: Revenue, Orders, Average Order Value vs previous week
- Daily revenue trend chart
- Top 5 product categories by revenue
- Automated insight summary

## Tech Stack

- Python
- Pandas — data processing
- Matplotlib — chart generation
- FPDF2 — PDF generation

## Dataset

Brazilian E-Commerce Public Dataset by Olist (Kaggle)
100k+ real orders from 2016–2018

## How to run

1. Clone the repo
2. Install dependencies:
   pip install -r requirements.txt
3. Place CSV files in the data/ folder
4. Run:
   python report_generator.py
5. Find the report in output/weekly_report.pdf

## Project Structure

ecommerce-weekly-report/
├── data/                  # Input CSV files
├── output/                # Generated charts and PDF
├── report_generator.py    # Main script
├── requirements.txt
└── README.md