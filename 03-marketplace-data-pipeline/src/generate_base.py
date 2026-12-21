"""Generate reproducible, entirely fictional coffee marketplace transactions at daily grain."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def generate(seed=42):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2025-01-01", periods=365)
    rows = []
    for idx in range(8):
        sku = f"CF-{idx+1:03}"
        category = "Ground" if idx < 3 else "Beans"
        weight = 250 if idx < 3 else 1000
        base = [490, 550, 620, 1190, 1390, 1590, 1790, 1990][idx]
        cost = round(base * (0.40 + 0.02*(idx % 3)))
        for mp_i, mp in enumerate(["Marketplace A", "Marketplace B"]):
            elasticity = -1.15 - 0.22*idx - 0.16*mp_i
            level = 70 + (7-idx)*15 + mp_i*10
            for t, date in enumerate(dates):
                weekend = int(date.dayofweek >= 5)
                promo = int(rng.random() < 0.19)
                ad = float(np.clip(rng.normal(1 + .25*promo, .20), .45, 1.8))
                competitor = round(base * np.exp(rng.normal(0, .075)), 2)
                # Independent residual price variation enables identification conditional on promotion.
                price = round(base * np.exp(rng.uniform(-.16, .14) - .075*promo), 0)
                season = .10*np.sin(2*np.pi*t/365) + .12*np.cos(2*np.pi*t/365)
                log_mu = (np.log(level) + elasticity*np.log(price/base) + .19*promo
                          + .11*weekend + .31*np.log(ad) + .47*np.log(competitor/base)
                          + season + .10*t/365)
                demand = rng.poisson(np.exp(log_mu))
                stockout = rng.random() < .045
                available = int(rng.integers(5,35)) if stockout else int(max(300, demand+10))
                sold = min(demand, available)
                commission = .19 + .025*mp_i
                logistics = (45 if weight==250 else 85) + 10*mp_i
                handling = 8 if weight==250 else 13
                rows.append(dict(date=date.date().isoformat(), sku=sku, marketplace=mp,
                    category=category, weight_g=weight, reference_price=base,
                    price=price, competitor_price=competitor, promo=promo, ad_index=round(ad,4),
                    available_units=available, units_sold=sold, stockout=int(sold==available),
                    unit_cogs=cost, commission_rate=commission, logistics_per_unit=logistics,
                    handling_per_unit=handling))
    return pd.DataFrame(rows).sort_values(["date","marketplace","sku"]).reset_index(drop=True)

if __name__ == "__main__":
    df = generate()
    df.to_csv(ROOT/"data"/"daily_sales.csv",index=False)
    print(f"Generated {len(df):,} rows")
