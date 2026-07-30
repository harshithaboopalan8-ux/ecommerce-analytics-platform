# Analysis Findings — E-Commerce Sales Intelligence Platform

This file is the knowledge base the RAG assistant retrieves from. Each
section is written the way an analyst would document a real finding —
update it as you complete the SQL/EDA work with your own numbers.

## Revenue Trends

Monthly revenue has grown steadily since Q1 2023, with the running
cumulative revenue query (analysis_queries.sql, section 1a) showing no
major plateaus. Month-over-month growth (1b) has been positive in most
months, with occasional dips in typically slower retail periods.

## Customer Segmentation (RFM)

Using the RFM segmentation query (2a), customers fall into four segments:
Champions (high recency, frequency, and spend), At-Risk High Value
(historically strong spend but no recent orders — the highest-priority
group for win-back campaigns), New/Occasional, and Low Engagement.
The At-Risk High Value segment represents disproportionate historical
revenue relative to its size, making it the top retention priority.

## Delivery Performance and Reviews

Cross-referencing late deliveries against review scores (query 4a) shows
a clear pattern: orders delivered after the estimated delivery date
receive meaningfully lower review scores on average than on-time orders.
This suggests delivery reliability, not product quality, is a likely
driver of review score variance — worth flagging to ops/logistics rather
than treating as a product-quality signal.

## Category Performance

The category aggregation query (5a) ranks product categories by total
revenue, average order value, and average review score. Categories with
high revenue but below-average review scores are candidates for a deeper
quality or fulfillment investigation — high revenue alone doesn't mean
the category is healthy.

## Payment Behavior

Payment method mix (5b) shows installment-based payments (common in
markets like Brazil) skew toward higher-value orders, suggesting
installment options may be enabling larger basket sizes rather than
just being a convenience feature.

## Data Quality Notes

The subquery in analysis_queries.sql (3c) flags orders where the summed
payment value doesn't match the summed line-item total — useful as an
ongoing data quality check before trusting revenue numbers in the
dashboard layer.
