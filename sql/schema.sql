-- ============================================================
-- E-Commerce Sales Intelligence Platform — Schema
-- Normalized (3NF) schema modeled on the Olist e-commerce
-- dataset structure. Designed to support joins, window
-- functions, CTEs, subqueries, and aggregation-heavy analysis.
-- ============================================================

DROP DATABASE IF EXISTS ecommerce_analytics;
CREATE DATABASE ecommerce_analytics;
USE ecommerce_analytics;

-- ---------------------------------------------
-- Customers
-- ---------------------------------------------
CREATE TABLE customers (
    customer_id       VARCHAR(32) PRIMARY KEY,
    customer_city      VARCHAR(100),
    customer_state      VARCHAR(2),
    signup_date         DATE NOT NULL
);

-- ---------------------------------------------
-- Products
-- ---------------------------------------------
CREATE TABLE products (
    product_id         VARCHAR(32) PRIMARY KEY,
    product_category    VARCHAR(100) NOT NULL,
    product_weight_g     DECIMAL(10,2),
    product_price_base   DECIMAL(10,2) NOT NULL
);

-- ---------------------------------------------
-- Orders
-- ---------------------------------------------
CREATE TABLE orders (
    order_id           VARCHAR(32) PRIMARY KEY,
    customer_id         VARCHAR(32) NOT NULL,
    order_status         VARCHAR(20) NOT NULL,   -- delivered, shipped, canceled, etc.
    order_purchase_ts     DATETIME NOT NULL,
    order_delivered_ts     DATETIME NULL,
    order_estimated_delivery_ts DATETIME NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

-- ---------------------------------------------
-- Order Items (line items — supports multi-product orders)
-- ---------------------------------------------
CREATE TABLE order_items (
    order_item_id       INT AUTO_INCREMENT PRIMARY KEY,
    order_id            VARCHAR(32) NOT NULL,
    product_id           VARCHAR(32) NOT NULL,
    quantity             INT NOT NULL DEFAULT 1,
    price                 DECIMAL(10,2) NOT NULL,
    freight_value          DECIMAL(10,2) DEFAULT 0,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- ---------------------------------------------
-- Payments
-- ---------------------------------------------
CREATE TABLE payments (
    payment_id          INT AUTO_INCREMENT PRIMARY KEY,
    order_id             VARCHAR(32) NOT NULL,
    payment_type          VARCHAR(30) NOT NULL,  -- credit_card, boleto, wallet, etc.
    payment_installments    INT DEFAULT 1,
    payment_value          DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- ---------------------------------------------
-- Reviews
-- ---------------------------------------------
CREATE TABLE reviews (
    review_id           VARCHAR(32) PRIMARY KEY,
    order_id             VARCHAR(32) NOT NULL,
    review_score           TINYINT NOT NULL CHECK (review_score BETWEEN 1 AND 5),
    review_creation_ts       DATETIME NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id)
);

-- ---------------------------------------------
-- Indexes to support the analytical queries
-- ---------------------------------------------
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_purchase_ts ON orders(order_purchase_ts);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_payments_order ON payments(order_id);
CREATE INDEX idx_reviews_order ON reviews(order_id);
