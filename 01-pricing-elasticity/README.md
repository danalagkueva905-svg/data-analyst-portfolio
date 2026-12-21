# Pricing & Demand Elasticity

Model price sensitivity and compare constrained pricing scenarios by expected contribution.

[← Portfolio](../README.md) · [Open analysis notebook](notebooks/pricing_analysis.ipynb) · [Source code](src/) · [Results](reports/) · [Data](data/)

> **Snapshot:** **6.92% WAPE** vs 16.52% for the price-free baseline.
>
> Independent case using synthetic data; not a deployed employer project or realized business result.

---

## Business question

How much could product demand change after a price adjustment, and which price
maximizes expected contribution after marketplace fees and unit-variable costs?
Revenue alone can be misleading: lowering price may grow sales while destroying
contribution, and raising price may do the reverse.

## Results

| Metric | Result |
|---|---:|
| Daily SKU × marketplace observations | 5,840 |
| Products / marketplaces | 8 / 2 |
| Stockout-censored observations | 269 |
| Estimated elasticity models | 16 |
| Chronological holdout WAPE | 6.92% |
| Comparable baseline without price WAPE | 16.52% |

These are measurements **on the synthetic dataset only**, not commercial
improvements realized in production.

![Elasticity estimates and intervals](reports/figures/elasticity.png)

### Methodology

1. Simulate 365 days of sales, variable prices, promotion, competition, ad
   intensity, seasonality, and inventory censoring.
2. Audit grain and remove stockout-censored days for the demand fit.
3. Train separate log-linear regressions for each SKU and marketplace on
   January–September; evaluate October–December without refitting.
4. Compare with the same regression excluding the selling-price feature.
5. Estimate 90% percentile intervals by resampling calendar weeks (200
   replicates per segment). Small samples and synthetic assumptions limit them.
6. Apply Duan-style empirical smearing correction when exponentiating log
   predictions; evaluate WAPE and MAE in units.
7. Simulate price alternatives with covariates held fixed, restricted to observed
   training price support and ±10% of the reference scenario's current price.
   Select the price with maximum modeled daily contribution, including the
   current price as an option.

The fitted model is:

```text
log(Q) = intercept + beta * log(price/reference_price)
         + promotion + weekend + log(ad_index)
         + log(competitor_price/reference_price)
         + annual sin/cos + trend + error
```

Beta is own-price elasticity conditional on the other features. An elasticity of
-2 means approximately 2% lower demand for a 1% higher price, locally.

```text
contribution = predicted_units *
               (price * (1 - commission_rate)
                - unit_cogs - logistics_per_unit - handling_per_unit)
```

Advertising intensity is held fixed; ad spend, taxes, storage, returns and fixed
overheads are not modeled. Contribution is not net profit. A real rollout would
include these costs, competitor response, stock feasibility, and guardrails.

![Chronological holdout comparison](reports/figures/holdout.png)

### Example decision (CF-001, Marketplace A)

| Measure | Current | Modeled scenario |
|---|---:|---:|
| Price, RUB | 447.00 | 491.70 |
| Expected daily units | 222.3 | 201.5 |
| Expected daily contribution, RUB | 25,140 | 30,086 |

Estimated contribution difference: +4,947 RUB/day in this **illustrative**
scenario. Price is constrained by the +10% guardrail; the result is not proof of
the global optimum and not a promise of realized lift. The example is the
largest absolute modeled improvement among the 16 contexts, not an average.
The full list is in [price_scenarios.csv](reports/price_scenarios.csv).

![Contribution curve](reports/figures/price_optimization.png)

### Reproduce

Tested with Python 3, pandas 2.2.3, NumPy 2.3.5, scikit-learn 1.8.0 and
Matplotlib 3.10.8.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python src/generate_data.py
python src/run_analysis.py
python -m unittest discover -s tests -v
jupyter lab
```

Open [the analysis notebook](notebooks/pricing_analysis.ipynb).
The notebook uses the included reproducible report outputs and reproduces one
model directly; rerun the command-line pipeline to regenerate every model,
metric and figure. No credentials or network access are needed after installing
dependencies.

## Repository

- `data/`: synthetic daily sales and dictionary
- `src/`: generator, modeling functions, reporting pipeline
- `notebooks/`: walkthrough with rendered outputs
- `reports/`: model metrics, out-of-time predictions, scenario tables, figures
- `tests/`: reproducibility and economic guardrail checks

## Limitations and next steps

- Real marketplace prices may be endogenous (demand signals, promotions,
  algorithmic discounts); conditional regression alone does not identify a
  causal effect. Randomized pricing or a defensible quasi-experiment is needed.
- Dropping censored days can bias results if stockouts are demand-driven.
  Production models should estimate lost sales or explicitly model censoring.
- Synthetic data were deliberately generated from a compatible process, so the
  measured model quality is optimistic. Real data may contain many zero sales;
  use a count model or appropriate nonlinear alternatives.
- Split is a single chronological holdout, not rolling cross-validation. Annual
  seasonality has only one year of history and could be unstable.
- Point estimates select prices; bootstrap intervals quantify sensitivity of
  coefficients, not uncertainty in realized profit. Do not automate price
  changes without robust uncertainty checks and controlled testing.
- No cross-SKU cannibalization, competitor reaction, or inventory constraints in
  the hypothetical pricing decision. Markets and cost assumptions are fictional.
