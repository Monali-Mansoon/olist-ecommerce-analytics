"""All statistics and charts for the README. Run after `dbt build`:

python scripts/analyze.py

Prints every number (copy them into the README) and saves charts to results/.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.engine import URL  # noqa: E402

url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PG_PASSWORD"], host="localhost",
                 port=5432, database="olist")
engine = create_engine(url)
q = lambda sql: pd.read_sql(sql, engine)   # run SQL, get a pandas table back
os.makedirs("results", exist_ok=True)

# 1. Headline numbers
h = q("""
    select count(*) as orders, count(distinct customer_unique_id) as customers,
           sum(payment_value) as gmv, avg(payment_value) as aov
    from analytics.fct_orders
    where order_status = 'delivered' and in_analysis_window
""")
repeat = q("select avg(case when n_orders > 1 then 1.0 else 0 end) as r from analytics.dim_customers")
top20 = q("""select sum(monetary) filter (where m_score = 5) / sum(monetary) as s
             from analytics.mart_customer_rfm""")
print("== Headline ==")
print(h.round(2).to_string(index=False))
print("repeat-customer rate:", round(100 * repeat.r[0], 2), "%")
print("revenue share of top 20% spenders:", round(100 * top20.s[0], 1), "%")

# 2. Customer segments
seg = q("""select segment, count(*) as customers, sum(monetary) as revenue
           from analytics.mart_customer_rfm group by segment""")
seg["customer_share"] = seg.customers / seg.customers.sum()
seg["revenue_share"] = seg.revenue / seg.revenue.sum()
seg = seg.sort_values("revenue_share", ascending=False)
print("\n== RFM segments ==")
print(seg.round(3).to_string(index=False))
ax = seg.plot.barh(x="segment", y=["customer_share", "revenue_share"], figsize=(7, 4))
ax.set_title("Customer share vs revenue share by segment")
ax.invert_yaxis()
plt.tight_layout(); plt.savefig("results/rfm_segments.png", dpi=130); plt.close()

# 3. Cohort retention
coh = q("select * from analytics.mart_cohort_retention")
mat = coh.pivot(index="cohort_month", columns="months_since", values="retention").sort_index()
print("\n== Retention ==")
for k in (1, 3, 6):
    if k in mat:
        print(f"avg month-{k} retention:", round(100 * mat[k].mean(), 2), "%")
show = mat.loc[:, [c for c in mat.columns if 1 <= c <= 12]] * 100
fig, ax = plt.subplots(figsize=(10, 6))
im = ax.imshow(show.values, aspect="auto", cmap="Blues")
ax.set_xticks(range(show.shape[1]), show.columns)
ax.set_yticks(range(show.shape[0]), [d.strftime("%Y-%m") for d in show.index])
ax.set_xlabel("Months after first purchase"); ax.set_ylabel("First-purchase cohort")
ax.set_title("Repeat-purchase retention (%)")
fig.colorbar(im)
plt.tight_layout(); plt.savefig("results/cohort_retention.png", dpi=130); plt.close()

# 4. Hypothesis tests: are late orders reviewed worse?
d = q("""
    select review_score, is_bad_review::int as bad, is_late::int as late,
           freight_value, n_items, n_sellers, customer_state, main_payment_type
    from analytics.fct_orders
    where order_status = 'delivered' and in_analysis_window
      and review_score is not null and delay_days is not null
""")
late, ontime = d[d.late == 1].review_score, d[d.late == 0].review_score
print("\n== Late delivery vs reviews ==")
print("share late:", round(100 * d.late.mean(), 1), "%")
print("avg review late vs on time:", round(late.mean(), 2), "vs", round(ontime.mean(), 2))
print("Welch t-test:", stats.ttest_ind(late, ontime, equal_var=False))
print("Mann-Whitney:", stats.mannwhitneyu(late, ontime))
print("bad-review rate late vs on time:",
      round(100 * d[d.late == 1].bad.mean(), 1), "% vs", round(100 * d[d.late == 0].bad.mean(), 1), "%")

# 5. Logistic regression with controls
top = d.customer_state.value_counts().index[:8]
d["state"] = np.where(d.customer_state.isin(top), d.customer_state, "other")
d["log_freight"] = np.log1p(d.freight_value)
m = smf.logit("bad ~ late + log_freight + n_items + n_sellers + C(state) + C(main_payment_type)",
              data=d).fit(disp=0)
odds = np.exp(m.params["late"])
lo, hi = np.exp(m.conf_int().loc["late"])
print(f"odds ratio for late: {odds:.2f} (95% CI {lo:.2f}-{hi:.2f}), n = {int(m.nobs):,}")

# 6. Bad reviews by delivery timing
b = q("select * from analytics.mart_delivery_reviews order by delivery_bucket")
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(b.delivery_bucket.str[3:], b.bad_review_rate * 100, color="#c0504d")
ax.set_ylabel("% of orders with a 1-2 star review")
ax.set_title("Bad reviews rise sharply once orders are late")
plt.xticks(rotation=15); plt.tight_layout()
plt.savefig("results/bad_reviews_by_delivery.png", dpi=130); plt.close()

print("\nCharts saved in results/")
