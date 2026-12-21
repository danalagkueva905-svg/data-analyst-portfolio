"""Run the complete analysis, persist reproducible tables and publication-ready figures."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pricing import analyze

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"
FIG=OUT/"figures"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"axes.spines.top":False,
                     "axes.spines.right":False,"axes.titleweight":"bold","axes.labelcolor":"#34495e",
                     "xtick.color":"#34495e","ytick.color":"#34495e","figure.facecolor":"white"})
BLUE="#257D8A"; GOLD="#D58D38"; DARK="#183746"
def save(fig,name):
    fig.savefig(FIG/name,dpi=160,bbox_inches="tight",facecolor="white")
    plt.close(fig)

def main():
    FIG.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(ROOT/"data"/"daily_sales.csv")
    m,p,r,c=analyze(raw)
    m.to_csv(OUT/"model_metrics.csv",index=False); p.to_csv(OUT/"holdout_predictions.csv",index=False)
    r.to_csv(OUT/"price_scenarios.csv",index=False)
    m=m.sort_values("elasticity")
    labels=m.sku+" · "+m.marketplace.str[-1]
    fig,ax=plt.subplots(figsize=(9,6))
    ax.errorbar(m.elasticity,range(len(m)),xerr=np.vstack([m.elasticity-m.ci90_low,m.ci90_high-m.elasticity]).clip(0),
        fmt="o",color=BLUE,ecolor="#9CC5CA",capsize=3)
    ax.set_yticks(range(len(m)),labels); ax.axvline(-1,ls="--",color=GOLD,lw=1.4)
    ax.set_xlabel("Price elasticity (90% block-bootstrap interval)")
    ax.set_title("Demand responds differently across SKU × marketplace")
    ax.grid(axis="x",alpha=.16); save(fig,"elasticity.png")
    daily=p.groupby("date")[["units_sold","prediction","baseline"]].sum()
    wk=daily.resample("W").mean()
    fig,ax=plt.subplots(figsize=(10,4))
    ax.plot(wk.index,wk.units_sold,label="Observed",color=DARK,lw=2)
    ax.plot(wk.index,wk.prediction,label="Price-aware model",color=BLUE,lw=2)
    ax.plot(wk.index,wk.baseline,label="No-price baseline",color=GOLD,ls="--")
    ax.set_title("Chronological holdout: mean daily sales per week (in-stock observations)")
    ax.set_ylabel("Units per day"); ax.legend(frameon=False,ncol=3); ax.grid(axis="y",alpha=.16)
    fig.autofmt_xdate(); save(fig,"holdout.png")
    row=r.sort_values("expected_change",ascending=False).iloc[0]
    key=(row.sku,row.marketplace)
    curve=c[key]
    fig,ax=plt.subplots(figsize=(9,4.5))
    ax.plot(curve.price,curve.contribution,color=BLUE,lw=2.6)
    ax.scatter(row.current_price,row.base_contribution,color=GOLD,s=65,label="Current price",zorder=3)
    ax.scatter(row.recommended_price,row.scenario_contribution,color=DARK,s=65,label="Best in allowed range",zorder=3)
    ax.set_title(f"Illustrative scenario: {row.sku} · {row.marketplace}")
    ax.set_xlabel("Selling price, RUB"); ax.set_ylabel("Daily contribution, RUB")
    ax.legend(frameon=False); ax.grid(alpha=.15); save(fig,"price_optimization.png")
    err=(p.units_sold-p.prediction).abs().sum()/p.units_sold.sum()
    base=(p.units_sold-p.baseline).abs().sum()/p.units_sold.sum()
    print(f"Rows={len(raw)}; stockouts={raw.stockout.sum()}; groups={len(m)}; holdout WAPE={err:.2%}; baseline={base:.2%}")
    print(m[["sku","marketplace","elasticity","wape"]].to_string(index=False))
    print(row.to_string())
if __name__=="__main__": main()
