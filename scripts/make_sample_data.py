"""Write small synthetic CSVs with the exact Olist file names and columns, so the pipeline can be
tested before downloading the real data. The numbers mean nothing; only the shape matches.

python scripts/make_sample_data.py --out data/sample
"""
import argparse
import os

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="data/sample")
ap.add_argument("--customers", type=int, default=4000)
a = ap.parse_args()
rng = np.random.default_rng(7)
os.makedirs(a.out, exist_ok=True)

states = ["SP", "RJ", "MG", "RS", "PR", "SC", "BA", "DF"]
cats = ["cama_mesa_banho", "beleza_saude", "esporte_lazer", "informatica_acessorios", "moveis_decoracao",
        "utilidades_domesticas", "relogios_presentes", "telefonia"]
cats_en = ["bed_bath_table", "health_beauty", "sports_leisure", "computers_accessories", "furniture_decor",
           "housewares", "watches_gifts", "telephony"]

uids = [f"u{i:05d}" for i in range(a.customers)]
n_orders_per = np.where(rng.random(a.customers) < 0.04, rng.integers(2, 4, a.customers), 1)
products = pd.DataFrame({
    "product_id": [f"p{i:04d}" for i in range(400)],
    "product_category_name": rng.choice(cats + [None], 400, p=[0.12] * 8 + [0.04]),
    "product_name_lenght": rng.integers(10, 60, 400), "product_description_lenght": rng.integers(50, 2000, 400),
    "product_photos_qty": rng.integers(1, 6, 400), "product_weight_g": rng.integers(100, 15000, 400),
    "product_length_cm": rng.integers(10, 80, 400), "product_height_cm": rng.integers(2, 60, 400),
    "product_width_cm": rng.integers(8, 60, 400)})
sellers = pd.DataFrame({"seller_id": [f"s{i:03d}" for i in range(120)],
                        "seller_zip_code_prefix": rng.integers(1000, 99999, 120),
                        "seller_city": "sao paulo", "seller_state": rng.choice(states, 120)})
price_of = dict(zip(products.product_id, np.round(rng.lognormal(4.3, 0.8, 400), 2)))

orders, customers, items, pays, reviews = [], [], [], [], []
start = pd.Timestamp("2017-01-01")
oid = 0
for uid, k in zip(uids, n_orders_per):
    state = rng.choice(states)
    first = start + pd.Timedelta(days=int(rng.integers(0, 600)))
    for j in range(k):
        cid = f"c{oid:06d}"
        purchase = first + pd.Timedelta(days=int(j * rng.integers(20, 120))) + pd.Timedelta(hours=int(rng.integers(0, 24)))
        if purchase > pd.Timestamp("2018-08-31"):
            continue
        status = rng.choice(["delivered", "shipped", "canceled", "unavailable"], p=[0.96, 0.02, 0.01, 0.01])
        est = purchase + pd.Timedelta(days=int(rng.integers(15, 35)))
        delay = int(rng.normal(-10, 8)) + (int(rng.integers(5, 25)) if rng.random() < 0.08 else 0)
        delivered = est + pd.Timedelta(days=delay) if status == "delivered" else pd.NaT
        orders.append(dict(order_id=f"o{oid:06d}", customer_id=cid, order_status=status,
                           order_purchase_timestamp=purchase, order_approved_at=purchase + pd.Timedelta(hours=2),
                           order_delivered_carrier_date=purchase + pd.Timedelta(days=2) if status == "delivered" else pd.NaT,
                           order_delivered_customer_date=delivered, order_estimated_delivery_date=est.normalize()))
        customers.append(dict(customer_id=cid, customer_unique_id=uid, customer_zip_code_prefix=int(rng.integers(1000, 99999)),
                              customer_city="sao paulo", customer_state=state))
        n_items = 1 if rng.random() < 0.88 else int(rng.integers(2, 4))
        total = 0.0
        for it in range(1, n_items + 1):
            pid = rng.choice(products.product_id)
            fr = round(float(rng.uniform(8, 40)), 2)
            items.append(dict(order_id=f"o{oid:06d}", order_item_id=it, product_id=pid, seller_id=rng.choice(sellers.seller_id),
                              shipping_limit_date=purchase + pd.Timedelta(days=5), price=price_of[pid], freight_value=fr))
            total += price_of[pid] + fr
        pays.append(dict(order_id=f"o{oid:06d}", payment_sequential=1,
                         payment_type=rng.choice(["credit_card", "boleto", "voucher", "debit_card"], p=[0.74, 0.19, 0.05, 0.02]),
                         payment_installments=int(rng.integers(1, 10)), payment_value=round(total, 2)))
        late = status == "delivered" and delay > 0
        score = int(np.clip(rng.normal(2.4 if late else 4.3, 1.2), 1, 5).round())
        reviews.append(dict(review_id=f"r{oid:06d}", order_id=f"o{oid:06d}", review_score=score, review_comment_title=None,
                            review_comment_message=None, review_creation_date=(est + pd.Timedelta(days=1)).normalize(),
                            review_answer_timestamp=est + pd.Timedelta(days=2)))
        oid += 1

files = {
    "olist_orders_dataset.csv": pd.DataFrame(orders), "olist_customers_dataset.csv": pd.DataFrame(customers),
    "olist_order_items_dataset.csv": pd.DataFrame(items), "olist_order_payments_dataset.csv": pd.DataFrame(pays),
    "olist_order_reviews_dataset.csv": pd.DataFrame(reviews), "olist_products_dataset.csv": products,
    "olist_sellers_dataset.csv": sellers,
    "product_category_name_translation.csv": pd.DataFrame({"product_category_name": cats, "product_category_name_english": cats_en}),
    "olist_geolocation_dataset.csv": pd.DataFrame({"geolocation_zip_code_prefix": [1001], "geolocation_lat": [-23.55],
                                                   "geolocation_lng": [-46.63], "geolocation_city": ["sao paulo"], "geolocation_state": ["SP"]}),
}
for name, df in files.items():
    df.to_csv(os.path.join(a.out, name), index=False)
print(f"wrote {len(orders)} orders, {a.customers} customers to {a.out}/")
