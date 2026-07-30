"""
Generates realistic, relationally-consistent sample e-commerce data
matching sql/schema.sql. Swap this for the real Olist dataset
(https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) by
pointing ingest_mysql.py at those CSVs instead -- the schema was
modeled after it, so column mapping is close to 1:1.

Usage:
    python generate_sample_data.py --n_customers 2000 --n_orders 6000
"""

import argparse
import random
import uuid
from datetime import datetime, timedelta

import pandas as pd
import numpy as np

random.seed(42)
np.random.seed(42)

STATES = ["SP", "RJ", "MG", "RS", "PR", "SC", "BA", "GO", "PE", "CE"]
CATEGORIES = [
    "electronics", "home_appliances", "fashion", "beauty",
    "sports_leisure", "furniture", "books", "toys", "groceries", "auto_parts",
]
PAYMENT_TYPES = ["credit_card", "boleto", "debit_card", "wallet"]
ORDER_STATUSES_WEIGHTED = (
    ["delivered"] * 80 + ["shipped"] * 10 + ["canceled"] * 7 + ["processing"] * 3
)


def rand_date(start, end):
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def gen_customers(n):
    start, end = datetime(2023, 1, 1), datetime(2025, 6, 1)
    rows = []
    for _ in range(n):
        rows.append({
            "customer_id": str(uuid.uuid4())[:12],
            "customer_city": f"city_{random.randint(1, 60)}",
            "customer_state": random.choice(STATES),
            "signup_date": rand_date(start, end).date(),
        })
    return pd.DataFrame(rows)


def gen_products(n=300):
    rows = []
    for _ in range(n):
        category = random.choice(CATEGORIES)
        base_price = {
            "electronics": (150, 2500), "home_appliances": (80, 1800),
            "fashion": (20, 300), "beauty": (10, 150),
            "sports_leisure": (20, 600), "furniture": (100, 3000),
            "books": (10, 90), "toys": (15, 250),
            "groceries": (5, 80), "auto_parts": (30, 900),
        }[category]
        rows.append({
            "product_id": str(uuid.uuid4())[:12],
            "product_category": category,
            "product_weight_g": round(random.uniform(100, 8000), 2),
            "product_price_base": round(random.uniform(*base_price), 2),
        })
    return pd.DataFrame(rows)


def gen_orders_and_items(customers, products, n_orders):
    orders, items, payments, reviews = [], [], [], []
    start, end = datetime(2023, 3, 1), datetime(2025, 6, 30)
    cust_ids = customers["customer_id"].tolist()
    prod_records = products.to_dict("records")

    # give some customers repeat-purchase behavior (power law-ish)
    weights = np.random.pareto(2.0, size=len(cust_ids)) + 0.1

    for i in range(n_orders):
        order_id = str(uuid.uuid4())[:14]
        customer_id = random.choices(cust_ids, weights=weights, k=1)[0]
        purchase_ts = rand_date(start, end)
        status = random.choice(ORDER_STATUSES_WEIGHTED)

        delivered_ts, estimated_ts = None, None
        if status == "delivered":
            estimated_ts = purchase_ts + timedelta(days=random.randint(5, 15))
            # ~25% of orders arrive late
            actual_days = random.randint(3, 12) if random.random() > 0.25 else random.randint(13, 22)
            delivered_ts = purchase_ts + timedelta(days=actual_days)

        orders.append({
            "order_id": order_id,
            "customer_id": customer_id,
            "order_status": status,
            "order_purchase_ts": purchase_ts,
            "order_delivered_ts": delivered_ts,
            "order_estimated_delivery_ts": estimated_ts,
        })

        n_items = random.choices([1, 2, 3], weights=[70, 22, 8])[0]
        order_total = 0
        for _ in range(n_items):
            prod = random.choice(prod_records)
            qty = random.choices([1, 2], weights=[85, 15])[0]
            price = round(prod["product_price_base"] * random.uniform(0.9, 1.15), 2)
            freight = round(price * random.uniform(0.03, 0.12), 2)
            order_total += price * qty + freight
            items.append({
                "order_id": order_id,
                "product_id": prod["product_id"],
                "quantity": qty,
                "price": price,
                "freight_value": freight,
            })

        if status != "processing":
            payments.append({
                "order_id": order_id,
                "payment_type": random.choice(PAYMENT_TYPES),
                "payment_installments": random.choice([1, 1, 1, 2, 3, 6, 10]),
                "payment_value": round(order_total, 2),
            })

        if status == "delivered":
            # late deliveries skew review scores down
            is_late = delivered_ts and estimated_ts and delivered_ts > estimated_ts
            score = random.choices([1, 2, 3, 4, 5], weights=[15, 15, 20, 25, 25])[0] \
                if is_late else random.choices([1, 2, 3, 4, 5], weights=[3, 5, 12, 30, 50])[0]
            reviews.append({
                "review_id": str(uuid.uuid4())[:12],
                "order_id": order_id,
                "review_score": score,
                "review_creation_ts": delivered_ts + timedelta(days=random.randint(1, 6)),
            })

    return (pd.DataFrame(orders), pd.DataFrame(items),
            pd.DataFrame(payments), pd.DataFrame(reviews))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n_customers", type=int, default=2000)
    parser.add_argument("--n_orders", type=int, default=6000)
    parser.add_argument("--out_dir", default="../data/raw")
    args = parser.parse_args()

    customers = gen_customers(args.n_customers)
    products = gen_products()
    orders, items, payments, reviews = gen_orders_and_items(customers, products, args.n_orders)

    customers.to_csv(f"{args.out_dir}/customers.csv", index=False)
    products.to_csv(f"{args.out_dir}/products.csv", index=False)
    orders.to_csv(f"{args.out_dir}/orders.csv", index=False)
    items.to_csv(f"{args.out_dir}/order_items.csv", index=False)
    payments.to_csv(f"{args.out_dir}/payments.csv", index=False)
    reviews.to_csv(f"{args.out_dir}/reviews.csv", index=False)

    print(f"Generated: {len(customers)} customers, {len(products)} products, "
          f"{len(orders)} orders, {len(items)} order_items, "
          f"{len(payments)} payments, {len(reviews)} reviews")
    print(f"Saved to {args.out_dir}/")


if __name__ == "__main__":
    main()
