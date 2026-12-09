# Backtest results

Rolling origin, last 12 weeks, 30 series (6 stores x 5 categories).

| model                 |   WAPE % |   bias % |   MAE (units) |
|:----------------------|---------:|---------:|--------------:|
| LightGBM              |     27.5 |     -2.7 |          6.23 |
| 4-week moving average |     30.8 |     -6   |          6.99 |
| Naive (last week)     |     36.6 |     -2.9 |          8.29 |
