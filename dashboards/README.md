# Dashboards

Place your Tableau workbook (.twbx) and Excel pivot workbook (.xlsx) here.


## E-Commerce Sales Dashboard (Tableau Public)
**Tableau**:
[View live dashboard](https://public.tableau.com/app/profile/harshitha.boopalan/viz/E-CommerceSalesIntelligenceDashboard_17860480460630/E-CommerceSalesDashboard)

Built from `data/processed/category_revenue.csv` and `order_values.csv`,
exported by `notebooks/01_eda_and_insights.ipynb`.

- **Revenue by Category** — total revenue per product category, sorted descending
- **Order Value Distribution** — histogram showing most orders cluster at lower
  values, with a long tail of high-value outliers (same pattern flagged by the
  IQR outlier detection in the EDA notebook)

- **Excel**: build a PivotTable + a Power Query refresh from the same
  processed CSVs — use this to show a distinct skill (Power Query/PivotTables),
  not a duplicate of the Tableau dashboard.
