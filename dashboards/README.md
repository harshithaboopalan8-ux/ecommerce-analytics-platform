# Dashboards

## E-Commerce Power BI Report
**Power BI**: [View report PDF](./powerbi.pdf)

Includes DAX measures and Power Query transformations, with data quality 
reconciliation checks — surfaced a 21% missing-delivery-timestamp rate.

- **Total Revenue** — 5.26M
- **Average Order Value** — 876.86
- **Revenue by Product Category** and **Revenue by Year/Quarter/Month** trend views


## E-Commerce Sales Dashboard (Tableau Public)
**Tableau**:
[View live dashboard](https://public.tableau.com/app/profile/harshitha.boopalan/viz/E-CommerceSalesIntelligenceDashboard_17860480460630/E-CommerceSalesDashboard)

Built from `data/processed/category_revenue.csv` and `order_values.csv`,
exported by `notebooks/01_eda_and_insights.ipynb`.

- **Revenue by Category** — total revenue per product category, sorted descending
- **Order Value Distribution** — histogram showing most orders cluster at lower
  values, with a long tail of high-value outliers (same pattern flagged by the
  IQR outlier detection in the EDA notebook)

