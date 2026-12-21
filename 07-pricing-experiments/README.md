# Pricing Experiments · Switchback & DiD

Evaluate a simulated price intervention with a paired randomization test and a separate difference-in-differences example.

[← Portfolio](../README.md) · [Open analysis notebook](notebooks/analysis.ipynb) · [Source code](src/) · [Results](reports/) · [Data](data/)

> **Snapshot:** **448 matched pairs · p≈0.132**. The simulated positive contribution effect is inconclusive.
>
> Independent case using synthetic data; not a deployed employer project or realized business result.

---

## Business question

Evaluate a fictional +5% price treatment using randomized matched switchback periods, then demonstrate a separate observational DiD design.

## Approach and results

- 16 SKU/channel segments, four two-week blocks; match identical weekday within each block and randomize exactly one treated day per pair. No carryover or interference is assumed.
- Primary metric: daily contribution after commission, COGS, logistics, handling and fixed daily ad spend; secondary: units.
- Paired randomization inference under sharp null with 5,000 sign-flip draws. Bootstrap 16 segment means for an approximate 95% interval.
- Independent synthetic DiD demonstration: two groups, 6 pre / 6 post weeks, estimate difference-in-differences and a pre-period placebo.

**Results:** 448 matched pairs, mean contribution effect +485 RUB per segment-day, 95% cluster-bootstrap interval [−315, +1,263], randomization p≈0.132. Volume decreases by about 15 units per segment-day. **Do not claim a proven positive effect or roll out broadly.** DiD estimate +728 synthetic outcome units, placebo +1.86; descriptive only.

**Limitations:** no power calculation, no multiple-testing adjustments (one primary outcome), no washout, no interference, only 16 clusters. Real switchback windows must account for conversion lag, inventory and cross-product substitution. DiD needs parallel trends, no anticipatory effects and cluster-aware inference; placebo is not proof. Synthetic control is not implemented.

![Paired randomization null distribution](reports/figures/randomization.png)
![Pre- and post-intervention difference-in-differences](reports/figures/did.png)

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

- [switchback_effect.csv](reports/switchback_effect.csv)
- [did_estimate.csv](reports/did_estimate.csv)
