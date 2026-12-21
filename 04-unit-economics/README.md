# Marketplace unit economics

**Independent portfolio case — synthetic coffee marketplace data. Not an employer project.**

## Business question

Reconcile SKU-level P&L, compute weighted contribution rates, break-even price and price required for a target 20% contribution margin.

## Approach and results

- Aggregate money and units before calculating ratios.
- Contribution = revenue − commission − product cost − logistics − handling − advertising spend.
- Break-even p = unit variable cost / (1 − commission rate); target p = unit variable cost / (1 − commission rate − target contribution margin).
- Stress commission +5 percentage points; keep volume and per-unit variable cost fixed.

**Results:** fictional revenue RUB 896.4m, contribution RUB 241.8m, 26.98% contribution margin; two SKU/channel segments are below the 20% target.

**Limitations:** no taxes, returns, storage or fixed overheads. Historical weighted ad cost per unit is held constant; price changes may change volume, fee and ad intensity. Price thresholds are accounting scenarios, not causal optimal prices.

![waterfall.png](reports/figures/waterfall.png)
![margin.png](reports/figures/margin.png)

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

- [sku_pnl.csv](reports/sku_pnl.csv)
- [price_thresholds.csv](reports/price_thresholds.csv)
- [fee_stress.csv](reports/fee_stress.csv)
