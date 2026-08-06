"""
Loads CSVs from data/raw/ into the MySQL schema defined in sql/schema.sql.
Run sql/schema.sql first (e.g. `mysql -u root -p < sql/schema.sql`), then:

    python ingest_mysql.py --host localhost --user root --password YOURPW

Requires: pip install mysql-connector-python pandas
"""

import argparse
import pandas as pd
import mysql.connector
from mysql.connector import Error


TABLE_ORDER = [
    ("customers", "../data/raw/customers.csv"),
    ("products", "../data/raw/products.csv"),
    ("orders", "../data/raw/orders.csv"),
    ("order_items", "../data/raw/order_items.csv"),
    ("payments", "../data/raw/payments.csv"),
    ("reviews", "../data/raw/reviews.csv"),
]


def load_table(cursor, conn, table_name, csv_path):
    df = pd.read_csv(csv_path)
    df = df.astype(object).where(pd.notnull(df), None)  # NaN -> NULL
    
    # order_items has an auto-increment PK not in the CSV; drop if present
    cols = [c for c in df.columns if c not in ("order_item_id", "payment_id")]
    placeholders = ", ".join(["%s"] * len(cols))
    col_list = ", ".join(cols)
    insert_sql = f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})"

    rows = [tuple(r) for r in df[cols].itertuples(index=False, name=None)]
    batch_size = 1000
    for i in range(0, len(rows), batch_size):
        cursor.executemany(insert_sql, rows[i:i + batch_size])
    conn.commit()
    print(f"  Loaded {len(rows)} rows into {table_name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--user", default="root")
    parser.add_argument("--password", default="")
    parser.add_argument("--database", default="ecommerce_analytics")
    args = parser.parse_args()

    try:
        conn = mysql.connector.connect(
            host=args.host, user=args.user, password=args.password, database=args.database
        )
        cursor = conn.cursor()
        print(f"Connected to {args.database}. Loading tables...")
        for table_name, csv_path in TABLE_ORDER:
            load_table(cursor, conn, table_name, csv_path)
        print("Done.")
    except Error as e:
        print(f"MySQL error: {e}")
    finally:
        if "conn" in locals() and conn.is_connected():
            cursor.close()
            conn.close()


if __name__ == "__main__":
    main()
