-- ============================================================
-- E-Commerce Sales Intelligence Platform — Analysis Queries
-- Every query below answers a real business question.
-- Organized by technique so the depth is easy for a reviewer
-- to scan, but each one is written as an analyst would use it,
-- not as a syntax demo.
-- ============================================================

USE ecommerce_analytics;

-- ============================================================
-- 1. WINDOW FUNCTIONS
-- ============================================================

-- 1a. Running (cumulative) monthly revenue — "are we growing?"
SELECT
    DATE_FORMAT(o.order_purchase_ts, '%Y-%m') AS order_month,
    SUM(oi.price + oi.freight_value) AS monthly_revenue,
    SUM(SUM(oi.price + oi.freight_value)) OVER (
        ORDER BY DATE_FORMAT(o.order_purchase_ts, '%Y-%m')
    ) AS running_revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY order_month
ORDER BY order_month;

-- 1b. Month-over-month revenue growth % — "how fast are we growing?"
WITH monthly AS (
    SELECT
        DATE_FORMAT(o.order_purchase_ts, '%Y-%m') AS order_month,
        SUM(oi.price + oi.freight_value) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY order_month
)
SELECT
    order_month,
    revenue,
    LAG(revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (ORDER BY order_month))
        / LAG(revenue) OVER (ORDER BY order_month) * 100, 2
    ) AS mom_growth_pct
FROM monthly
ORDER BY order_month;

-- 1c. Rank customers by lifetime spend within their state
-- "who are the top 3 customers per state, for regional account outreach?"
WITH customer_spend AS (
    SELECT
        c.customer_id,
        c.customer_state,
        SUM(oi.price + oi.freight_value) AS lifetime_spend
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_id, c.customer_state
),
ranked AS (
    SELECT
        *,
        RANK() OVER (PARTITION BY customer_state ORDER BY lifetime_spend DESC) AS state_rank
    FROM customer_spend
)
SELECT * FROM ranked WHERE state_rank <= 3
ORDER BY customer_state, state_rank;

-- 1d. Days since previous order per customer — reorder gap, for churn signals
SELECT
    customer_id,
    order_id,
    order_purchase_ts,
    DATEDIFF(
        order_purchase_ts,
        LAG(order_purchase_ts) OVER (PARTITION BY customer_id ORDER BY order_purchase_ts)
    ) AS days_since_prev_order
FROM orders
WHERE order_status = 'delivered'
ORDER BY customer_id, order_purchase_ts;


-- ============================================================
-- 2. CTEs — multi-step logic kept readable
-- ============================================================

-- 2a. RFM Segmentation (Recency, Frequency, Monetary)
-- "which customers are high-value and at risk of churning?"
WITH order_summary AS (
    SELECT
        c.customer_id,
        MAX(o.order_purchase_ts) AS last_order_date,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.price + oi.freight_value) AS monetary
    FROM customers c
    JOIN orders o ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_id
),
rfm_scores AS (
    SELECT
        customer_id,
        DATEDIFF((SELECT MAX(order_purchase_ts) FROM orders), last_order_date) AS recency_days,
        frequency,
        monetary,
        NTILE(4) OVER (ORDER BY DATEDIFF((SELECT MAX(order_purchase_ts) FROM orders), last_order_date) DESC) AS recency_score,
        NTILE(4) OVER (ORDER BY frequency ASC) AS frequency_score,
        NTILE(4) OVER (ORDER BY monetary ASC) AS monetary_score
    FROM order_summary
)
SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    recency_score + frequency_score + monetary_score AS rfm_total,
    CASE
        WHEN recency_score >= 3 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'Champion'
        WHEN recency_score <= 2 AND frequency_score >= 3 AND monetary_score >= 3 THEN 'At-Risk High Value'
        WHEN recency_score >= 3 AND frequency_score <= 2 THEN 'New / Occasional'
        ELSE 'Low Engagement'
    END AS segment
FROM rfm_scores
ORDER BY rfm_total DESC;

-- 2b. Cohort retention — group customers by signup month, track activity in later months
WITH first_purchase AS (
    SELECT
        customer_id,
        DATE_FORMAT(MIN(order_purchase_ts), '%Y-%m') AS cohort_month
    FROM orders
    WHERE order_status = 'delivered'
    GROUP BY customer_id
),
activity AS (
    SELECT
        o.customer_id,
        DATE_FORMAT(o.order_purchase_ts, '%Y-%m') AS activity_month
    FROM orders o
    WHERE o.order_status = 'delivered'
)
SELECT
    fp.cohort_month,
    TIMESTAMPDIFF(MONTH, STR_TO_DATE(CONCAT(fp.cohort_month, '-01'), '%Y-%m-%d'),
                          STR_TO_DATE(CONCAT(a.activity_month, '-01'), '%Y-%m-%d')) AS month_offset,
    COUNT(DISTINCT a.customer_id) AS active_customers
FROM first_purchase fp
JOIN activity a ON a.customer_id = fp.customer_id
GROUP BY fp.cohort_month, month_offset
ORDER BY fp.cohort_month, month_offset;


-- ============================================================
-- 3. SUBQUERIES
-- ============================================================

-- 3a. Customers spending above their region's average — targeting for loyalty program
SELECT
    c.customer_id,
    c.customer_state,
    SUM(oi.price + oi.freight_value) AS customer_spend
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY c.customer_id, c.customer_state
HAVING SUM(oi.price + oi.freight_value) > (
    SELECT AVG(state_totals.state_customer_spend)
    FROM (
        SELECT c2.customer_state, c2.customer_id, SUM(oi2.price + oi2.freight_value) AS state_customer_spend
        FROM customers c2
        JOIN orders o2 ON o2.customer_id = c2.customer_id
        JOIN order_items oi2 ON oi2.order_id = o2.order_id
        WHERE o2.order_status = 'delivered' AND c2.customer_state = c.customer_state
        GROUP BY c2.customer_state, c2.customer_id
    ) AS state_totals
);

-- 3b. Products that have never been returned/canceled — "safe bet" products for promotion
SELECT product_id, product_category
FROM products
WHERE product_id NOT IN (
    SELECT DISTINCT oi.product_id
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.order_status = 'canceled'
);

-- 3c. Orders where payment value doesn't match the sum of line items — data quality check
SELECT o.order_id, p.total_paid, oi.total_line_items
FROM orders o
JOIN (
    SELECT order_id, SUM(payment_value) AS total_paid
    FROM payments GROUP BY order_id
) p ON p.order_id = o.order_id
JOIN (
    SELECT order_id, SUM(price + freight_value) AS total_line_items
    FROM order_items GROUP BY order_id
) oi ON oi.order_id = o.order_id
WHERE ABS(p.total_paid - oi.total_line_items) > 0.01;


-- ============================================================
-- 4. JOINS — multi-table fulfillment & experience analysis
-- ============================================================

-- 4a. Late deliveries and their review score impact
SELECT
    o.order_id,
    DATEDIFF(o.order_delivered_ts, o.order_estimated_delivery_ts) AS days_late,
    r.review_score
FROM orders o
JOIN reviews r ON r.order_id = o.order_id
WHERE o.order_delivered_ts > o.order_estimated_delivery_ts
ORDER BY days_late DESC;

-- 4b. Full order fulfillment view — customer, product, payment, review in one row
SELECT
    o.order_id,
    c.customer_state,
    p.product_category,
    oi.price,
    pay.payment_type,
    r.review_score
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN payments pay ON pay.order_id = o.order_id
LEFT JOIN reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered';


-- ============================================================
-- 5. AGGREGATIONS
-- ============================================================

-- 5a. Category-level performance: revenue, avg order value, avg review score
SELECT
    p.product_category,
    COUNT(DISTINCT oi.order_id) AS orders_count,
    SUM(oi.price + oi.freight_value) AS total_revenue,
    ROUND(AVG(oi.price), 2) AS avg_item_price,
    ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
JOIN orders o ON o.order_id = oi.order_id
LEFT JOIN reviews r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.product_category
ORDER BY total_revenue DESC;

-- 5b. Payment method mix and average installments per method
SELECT
    payment_type,
    COUNT(*) AS num_payments,
    ROUND(AVG(payment_installments), 1) AS avg_installments,
    SUM(payment_value) AS total_value
FROM payments
GROUP BY payment_type
ORDER BY total_value DESC;
