from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"
FIG=OUT/"figures"
KEY=["sku","marketplace"]
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold","figure.facecolor":"white","font.size":10})
BLUE="#247C89"; GOLD="#CB873D"; DARK="#213B4A"
def data():
    d=pd.read_csv(ROOT/"data/daily_sales.csv",parse_dates=["date"])
    assert not d.duplicated(["date",*KEY]).any()
    return d
def divide(a,b):
    return np.divide(a,b,out=np.full(np.shape(a),np.nan,dtype=float),where=np.asarray(b)!=0)
def save(df,name):
    df.to_csv(OUT/name,index=False)
def plot(fig,name):
    fig.savefig(FIG/name,dpi=150,bbox_inches="tight",facecolor="white"); plt.close(fig)
