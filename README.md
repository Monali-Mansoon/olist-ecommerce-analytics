# Olist E-commerce Analytics: Growth, Customers and Delivery

**Late deliveries are the biggest driver of bad reviews.** A late order has **17× the odds** of a 1–2 star review (logistic regression, 95% CI 16.3–18.3), and only **3%** of customers ever place a second order.

End-to-end analytics project on ~100k real orders from Olist, a Brazilian marketplace (Jan 2017 – Aug 2018):
**PostgreSQL → dbt (star schema + data tests) → Python statistics → Power BI dashboard.**

![Overview dashboard](screenshots/overview.png)

## Business questions
1. **Growth:** How fast is the marketplace growing, and which categories and states drive revenue?
2. **Customers:** Do first-time buyers come back, and which segments hold the revenue?
3. **Operations:** Does late delivery hurt reviews, and where should delivery be fixed first?

## Key results

| Finding | Number |
| --- | --- |
| Orders loaded / delivered orders analysed | 99,441 / 96,211 |
| Unique customers analysed | 93,104 |
| GMV / average order value | BRL 15.38M / BRL 159.81 |
| GMV growth, Jan–Aug 2018 vs Jan–Aug 2017 | 2.4× (BRL 8.45M vs 3.47M) |
| Revenue from the top 10 product categories | 62.5% |
| Customers who ever reorder | 3.0% |
| Average month-1 / month-3 cohort retention | 0.48% / 0.25% |
| Revenue from the top 20% of spenders | 53.5% |
| Orders delivered more than 1 day after the promised date | 6.7% |
| Average review: late vs on-time orders | 2.27 vs 4.29 |
| 1–2 star reviews: late vs on-time orders | 62.4% vs 9.2% |
| Odds ratio of a bad review if late (95% CI), n = 95,560 | 17.3 (16.3–18.3) |

### 1. Delivery: lateness drives bad reviews
| Delivery vs promised date (calendar days) | Orders | Avg review | 1–2 star rate |
| --- | ---: | ---: | ---: |
| 10+ days early | 61,270 | 4.32 | 8.9% |
| 1–9 days early | 26,632 | 4.23 | 10.0% |
| On time (±1 day) | 2,099 | 3.92 | 15.2% |
| 2–7 days late | 2,780 | 2.41 | 58.2% |
| 8+ days late | 2,779 | 1.70 | 79.3% |

- The gap holds after controlling for freight cost, items per order, number of sellers, customer state and payment type (logistic regression). Welch t-test and Mann–Whitney U test both give p < 0.001.
- Lateness is concentrated in a few places. **Rio de Janeiro (RJ)** is the second-largest market (12,310 orders) but has a 12.1% late rate, compared with 4.5% for São Paulo. **RJ, BA and CE** account for 17.5% of orders but **31.6% of late orders**.
- Late rates spike at peak season: 12.4% in Nov 2017 (Black Friday), then 14.1% and 19.0% in Feb and Mar 2018.

![Bad reviews by delivery timing](results/bad_reviews_by_delivery.png)
![Operations dashboard](screenshots/operations.png)

### 2. Customers: almost everyone buys once
- 97% of customers order only once; month-1 retention averages under 0.5% across all cohorts.
- RFM segmentation (SQL `ntile` on recency, frequency and spend):

| Segment | Customers | Customer share | Revenue share |
| --- | ---: | ---: | ---: |
| Hibernating | 40,656 | 43.5% | 28.5% |
| New high-value | 14,392 | 15.4% | 28.2% |
| At-risk high-value | 13,759 | 14.7% | 27.4% |
| New low-value | 21,750 | 23.3% | 10.3% |
| Loyal, lapsing | 1,599 | 1.7% | 3.1% |
| Champions | 1,202 | 1.3% | 2.5% |

![Customers dashboard](screenshots/customers.png)
![Cohort retention](results/cohort_retention.png)

## Recommendations
1. **Fix delivery in RJ, BA and CE first.** Review carriers and delivery-time estimates there: these three states produce a third of all late orders.
2. **Plan logistics capacity before Black Friday and Feb–Mar**, when late rates triple.
3. **Turn first orders into second orders.** Run a win-back campaign for *at-risk high-value* customers (14.7% of customers, 27.4% of revenue) and a second-order offer for *new high-value* customers.
4. **Keep delivery estimates honest.** Orders that arrive early review best, so a missed promise costs far more than a slightly longer estimate.

## How it works
```
Kaggle CSVs ──► load_raw.py ──► PostgreSQL (raw schema, all text)
                                     │
                                     ▼
            dbt: staging views ──► marts (star schema) ──► analytics tables
            (clean, cast, dedupe)   fct_orders, fct_order_items,   monthly KPIs, RFM,
                                    dim_customers/products/sellers  cohorts, delivery
                                     │
                     ┌───────────────┴───────────────┐
                     ▼                               ▼
         analyze.py / notebook               Power BI dashboard
         (t-test, Mann–Whitney, logit)       (3 pages)
```
- **Data quality:** 37 dbt models and tests pass (unique / not-null keys, accepted values, relationships, and a custom test that order payments match item totals).
- **Modelling choices:** customers are counted by `customer_unique_id` (Olist gives every order a new `customer_id`); orders with several reviews keep the latest; items and payments are aggregated before joining to avoid fan-out; incomplete months outside Jan 2017 – Aug 2018 are excluded. Details in [`notebooks/data_notes.md`](notebooks/data_notes.md) and metric definitions in [`notebooks/metrics.md`](notebooks/metrics.md).

## Tech stack
PostgreSQL 16 · dbt-postgres · SQL (CTEs, window functions) · Python (pandas, SQLAlchemy, SciPy, statsmodels, matplotlib) · Jupyter · Power BI (Power Query, DAX)

## Repository layout
```
models/staging/     7 staging models + source and schema tests
models/marts/       fact and dimension tables
models/analytics/   KPI, RFM, cohort, delivery, category and seller marts
tests/              custom data test
scripts/            load_raw.py, analyze.py, make_sample_data.py
notebooks/          analysis.ipynb, data_notes.md, metrics.md
dashboard/          Power BI file (.pbix)
screenshots/        dashboard pages
results/            charts produced by analyze.py
```

## Run it yourself
1. Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) from Kaggle and unzip the CSVs into `data/raw/` (not committed to this repo).
2. Create a PostgreSQL database called `olist`, then:
```bash
python -m venv .venv && .venv\Scripts\activate        # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
set PG_PASSWORD=<your postgres password>               # macOS/Linux: export PG_PASSWORD=...
set DBT_PROFILES_DIR=.
python scripts/load_raw.py
dbt build
python scripts/analyze.py
```
3. Open `dashboard/Olist_Ecommerce_Analytics.pbix` in Power BI Desktop and refresh it against your local database.

No data? `python scripts/make_sample_data.py` creates a small synthetic dataset to test the pipeline.

## Limitations
- Observational data: the delivery analysis shows a strong association, not a controlled experiment.
- Reviews exist only for orders where customers chose to leave one.
- The data is anonymised and covers one marketplace in one country.

## Data and licence
Data: [Olist, via Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed CC BY-NC-SA 4.0. Code in this repository is for portfolio and learning use.
