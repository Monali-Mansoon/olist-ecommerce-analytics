# Data notes

## Row counts (raw tables)
| Table | Rows |
| --- | ---: |
| orders | 99,441 |
| customers | 99,441 |
| order_items | 112,650 |
| payments | 103,886 |
| reviews | 99,224 |
| products | 32,951 |
| sellers | 3,095 |

## Findings from exploration
1. **customer_id vs customer_unique_id:** every order gets a new customer_id, so customers are counted by customer_unique_id.
2. **Incomplete months:** months outside Jan 2017 – Aug 2018 have very few orders and are excluded from trends.
3. **Orders with several reviews:** the most recently answered review is kept.
4. **Missing delivery dates / categories:** orders without a delivered date are left out of delivery analysis; products without a category are labelled `unknown`.
5. **Orders with several items or payments:** items and payments are aggregated per order before joining, to avoid double counting.

## Sanity numbers
- fct_orders rows: 99,441; all 37 dbt models and tests pass.
- Delivered orders in window / GMV / AOV / late rate: 96,211 / BRL 15,375,875 / BRL 159.81 / 6.7%

## Results
- Repeat-customer rate: 3.0%
- Top 20% spenders' revenue share: 53.5%
- Month-1 / month-3 retention (cohort average): 0.48% / 0.25%
- Avg review late vs on time: 2.27 vs 4.29
- Bad-review rate late vs on time: 62.4% vs 9.2%
- Odds ratio (95% CI): 17.3 (16.3–18.3), logistic regression controlling for freight, items, sellers, state and payment type; n = 95,560
