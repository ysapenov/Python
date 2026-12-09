# Data-quality report: `examples/orders_sample.csv`

503 rows × 7 columns. Checks: **3/6 passed**.

## Checks

| | Check | Detail |
|---|---|---|
| ❌ | `unique(order_line_id)` | 6 rows share a key |
| ✅ | `nulls(store_id) <= 0.0%` | 0.00% null |
| ❌ | `nulls(category) <= 0.0%` | 2.39% null |
| ❌ | `range(quantity) in [1.0, None]` | 2 rows out of range |
| ✅ | `range(unit_price) in [0.0, None]` | 0 rows out of range |
| ✅ | `freshness(date) <= 3d` | latest 2025-01-11, 2 days old |

## Column profile

| column        | dtype   |   nulls |   null % |   distinct |   distinct % of non-null |   min |    max |   outliers (IQR) | top value   |
|:--------------|:--------|--------:|---------:|-----------:|-------------------------:|------:|-------:|-----------------:|:------------|
| category      | str     |      12 |     2.39 |          5 |                     1.02 |       |        |                  | Accessories |
| date          | str     |       0 |     0    |         11 |                     2.19 |       |        |                  | 2025-01-01  |
| order_line_id | int64   |       0 |     0    |        500 |                    99.4  |  1    | 500    |                0 | 11          |
| quantity      | int64   |       0 |     0    |          5 |                     0.99 | -2    |   3    |                0 | 3           |
| status        | str     |       0 |     0    |          3 |                     0.6  |       |        |                  | completed   |
| store_id      | int64   |       0 |     0    |          6 |                     1.19 |  1    |   6    |                0 | 2           |
| unit_price    | float64 |       0 |     0    |        140 |                    27.83 | 14.38 | 202.75 |                4 | 94.98       |
