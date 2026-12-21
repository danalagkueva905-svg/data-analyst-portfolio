# Assortment Analytics · ABC/XYZ

Identify revenue concentration, stability of demand and candidates for availability or assortment review.

[← Portfolio](../README.md) · [Open analysis notebook](notebooks/analysis.ipynb) · [Source code](src/) · [Results](reports/) · [Data](data/)

> **Snapshot:** **30.85% of revenue** concentrated in the two highest-revenue products.
>
> Independent case using synthetic data; not a deployed employer project or realized business result.

---

## Business question

Identify revenue concentration, sales variability and portfolio actions at SKU level across both marketplaces.

## Approach and results

- ABC ranks by revenue share. A includes the crossing item at 80%; B includes the crossing item at 95%; C is remaining.
- XYZ uses coefficient of variation of full, non-stockout weekly demand: X ≤15%, Y ≤30%, Z >30%; U insufficient history.
- Overlay contribution margin and stockout rate; propose rule-based availability and assortment reviews.

**Results:** top two products account for 30.85% of revenue. All eight fictional SKUs have stable non-censored demand under the selected thresholds. No C items occur under this small portfolio and crossing-item convention; this is a result, not a missing category.

**Limitations:** censoring may select unusually low-demand weeks; CV is sensitive to seasonality; ABC thresholds are policy parameters. Do not delist solely by category. Add regional demand, strategic role and substitution to production decisions.

![ABC revenue concentration](reports/figures/pareto.png)
![Revenue and margin portfolio matrix](reports/figures/portfolio.png)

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

- [abc_xyz.csv](reports/abc_xyz.csv)
- [matrix.csv](reports/matrix.csv)
