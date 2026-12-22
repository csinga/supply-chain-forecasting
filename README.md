# Demand forecasts and replenishment timing

For a warehouse planner, the quantity needed during the next delivery lead time matters more than a single day’s forecast. This backtest selects a forecasting method on earlier demand, then evaluates it once on the last complete lead time.

| SKU | Selected method | Test demand | Forecast | Next reorder point |
| --- | --- | ---: | ---: | ---: |
| A | seasonal | 65 | 62 | 45 |
| B | smoothing | 58 | 55.04 | 63 |

## Run the example

The example uses only the Python 3.11+ standard library. Run these commands from the repository root.

```sh
python demand.py
python demand.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](demand.py) · [Tests](test_demand.py)

## How it works

Provide consecutive daily quantities for each SKU, including true zero-sales days. Compare a seasonal repeat, a two-period mean and exponential smoothing. Each fold predicts the next lead-time total from preceding observations. Choose minimum mean absolute error. Set a nonnegative stock buffer using an empirical quantile of signed underforecast errors. Refit through the latest day and round forecast plus buffer upward.

## Interpretation and limits

The simulation assumes fixed lead times and observed demand. Stockouts can censor sales and the sample quantile cannot guarantee a service level. Reorder points are illustrative units, not purchase orders.

Author · Cedric Singa
