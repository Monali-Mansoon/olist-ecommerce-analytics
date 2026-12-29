"""Load the Olist CSVs into PostgreSQL, schema 'raw', all columns as text.

python scripts/load_raw.py                      (reads data/raw/)
python scripts/load_raw.py --folder data/sample (synthetic test data)
"""
import argparse
import os

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ap = argparse.ArgumentParser()
ap.add_argument("--folder", default="data/raw")
folder = ap.parse_args().folder

url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PG_PASSWORD"], host="localhost",
                 port=5432, database="olist")
engine = create_engine(url)

FILES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

with engine.begin() as con:
    con.execute(text("create schema if not exists raw"))

for table, file in FILES.items():
    df = pd.read_csv(f"{folder}/{file}", dtype=str)
    with engine.begin() as con:   # cascade also drops dbt views built on it; dbt build recreates them
        con.execute(text(f"drop table if exists raw.{table} cascade"))
    df.to_sql(table, engine, schema="raw", if_exists="replace",
              index=False, chunksize=5000, method="multi")
    print(f"raw.{table}: {len(df):,} rows")
