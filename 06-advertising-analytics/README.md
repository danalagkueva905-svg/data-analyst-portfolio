# Advertising Efficiency

Compare ad costs and attributed performance with economics-based break-even thresholds.

[← Portfolio](../README.md) · [Open analysis notebook](notebooks/analysis.ipynb) · [Source code](src/) · [Results](reports/) · [Data](data/)

> **Snapshot:** **5.32% attributed DRR** overall; two SKU/channel combinations flagged for review.
>
> Independent case using synthetic data; not a deployed employer project or realized business result.

---

## Business question

Assess attributed advertising performance by SKU and marketplace, compare with contribution-based thresholds, and identify candidates for measured intervention.

## Approach and results

- Reconcile impressions, clicks, attributed orders, ad spend and attributed revenue with total sales; calculate CTR/CPC/CR/CPA/DRR/ROAS/TACOS as ratios of sums.
- Compare attributed DRR to pre-ad contribution margin as a rough break-even proxy.
- Rule flags identify weak conversion or spending exceeding the attribution-based threshold; no budget is changed automatically.

**Results:** synthetic total ad spend RUB 12.75m; attributed DRR 5.32%. CF-003 B and CF-001 B exceed the break-even proxy.

**Limitations:** attribution is not causal incremental revenue. The cost proxy assumes attributed orders have the segment-average cost mix; attribution window, cross-SKU halo, organic cannibalization, returns and tax are not modeled. Validate with holdout experiments before changing budget.

![Monthly advertising efficiency](reports/figures/efficiency.png)
![Advertising cost versus contribution threshold](reports/figures/sku_drr.png)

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

Open [analysis notebook](notebooks/analysis.ipynb). The notebook runs the analytical pipeline and displays results. Source data and dictionary are in `data/`, outputs are in `reports/`; `src/` contains code and a deterministic data generator. All prices and metrics are illustrative.

## Output tables

- [sku_ad_kpis.csv](reports/sku_ad_kpis.csv)
- [monthly_ads.csv](reports/monthly_ads.csv)
