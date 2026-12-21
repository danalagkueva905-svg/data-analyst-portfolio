# Demand forecasting & inventory planning

**Independent portfolio case — synthetic coffee marketplace data. Not an employer project.**

## Business question

Forecast the next seven days of unconstrained demand at SKU × marketplace level and compute a pack-rounded replenishment recommendation.

## Approach and results

- Features use only data available at the issue date: trailing sales, promotion, price ratio, calendar cycle.
- Stockout sales are replaced in lag features with a backward-looking median; all training/evaluation targets containing any censored day are excluded.
- Gradient boosting vs last-seven-days seasonal-naive proxy; train targets end before September, calibration before October, holdout from October.
- Calibration chooses the method and estimates a pooled one-sided 90th-percentile error buffer; no selection on holdout.
- Latest forecast + buffer − on-hand − confirmed inbound; clip to zero and round up to packs of 12.

**Results:** holdout WAPE 9.50% (boosting), 11.96% (last 7 days). The calibration-selected baseline is used for replenishment, requiring 4,668 units in this fictional snapshot. Lower holdout error does not override the prior model choice.

**Limitations:** pooled calibration is not a service-level guarantee; overlapping forecast windows make errors dependent; stockout exclusion may bias samples. Inbound assumed available within seven days, no lead-time variance or capacity constraint. Synthetic snapshot is separate from historical available-to-sell. No LightGBM dependency: scikit-learn histogram boosting is used.

![forecast.png](reports/figures/forecast.png)
![replenishment.png](reports/figures/replenishment.png)

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/generate_data.py
python src/analysis.py
python -m unittest discover -s tests -v
jupyter lab
```

Open [analysis notebook](notebooks/analysis.ipynb). The notebook runs the analytical pipeline and displays results. Source data and dictionary are in `data/`, outputs are in `reports/`; `src/` contains code and a deterministic data generator. All prices/metrics are illustrative.

## Output tables

- [metrics.csv](reports/metrics.csv)
- [replenishment.csv](reports/replenishment.csv)
