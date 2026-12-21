from common import *
from sklearn.ensemble import HistGradientBoostingRegressor

def features(d):
    parts=[]
    for _,g in d.groupby(KEY):
        g=g.sort_values("date").copy()
        observed=g.units_sold.where(g.stockout.eq(0))
        # Fill censoring only with information available on or before the issue date.
        proxy=observed.fillna(observed.shift().rolling(28,min_periods=3).median())
        g["last7"]=proxy.rolling(7,min_periods=7).sum()
        g["last14_mean"]=proxy.rolling(14,min_periods=14).mean()
        g["last28_mean"]=proxy.rolling(28,min_periods=28).mean()
        g["last28_std"]=proxy.rolling(28,min_periods=28).std()
        g["last7_promo"]=g.promo.rolling(7).mean()
        g["price_ratio"]=g.price/g.reference_price
        g["sin"]=np.sin(2*np.pi*g.date.dt.dayofyear/365)
        g["cos"]=np.cos(2*np.pi*g.date.dt.dayofyear/365)
        # Future targets: if any day is censored or absent, ignore that target.
        g["target"]=pd.concat([observed.shift(-i) for i in range(1,8)],axis=1).sum(axis=1,min_count=7)
        parts.append(g)
    frame=pd.concat(parts,ignore_index=True)
    cols=["last7","last14_mean","last28_mean","last28_std","last7_promo","price_ratio","sin","cos"]
    X=pd.concat([frame[cols],pd.get_dummies(frame[KEY],dtype=float)],axis=1)
    return frame,X

def main():
    f,X=features(data()); valid=X.notna().all(axis=1)
    train=valid&f.target.notna()&(f.date+pd.Timedelta(days=7)<"2025-09-01")
    cal=valid&f.target.notna()&(f.date>="2025-09-01")&(f.date+pd.Timedelta(days=7)<"2025-10-01")
    test=valid&f.target.notna()&(f.date>="2025-10-01")
    model=HistGradientBoostingRegressor(max_iter=130,max_leaf_nodes=15,l2_regularization=2,random_state=42).fit(X[train],f.loc[train,"target"])
    pred=np.maximum(0,model.predict(X[test])); baseline=f.loc[test,"last7"].to_numpy()
    e=f.loc[test,KEY+["date","target"]].copy();e["forecast"]=pred;e["baseline"]=baseline
    metrics=pd.DataFrame([{"model":n,"wape":abs(e.target-e[c]).sum()/e.target.sum(),"mae":abs(e.target-e[c]).mean(),"bias":(e[c]-e.target).sum()/e.target.sum()} for n,c in [("Gradient boosting","forecast"),("Last 7 days","baseline")]])
    # Select on calibration, not test. One-sided empirical buffer, not a guaranteed service level.
    yc=f.loc[cal,"target"].to_numpy(); pc=np.maximum(0,model.predict(X[cal])); bc=f.loc[cal,"last7"].to_numpy()
    use_ml=np.abs(yc-pc).sum()<=np.abs(yc-bc).sum()
    buffer=max(0,float(np.quantile(yc-(pc if use_ml else bc),.90)))
    latest=valid&(f.date==f.date.max())
    s=f.loc[latest,KEY+["date"]].copy()
    s["forecast_7d"]=np.maximum(0,model.predict(X[latest])) if use_ml else f.loc[latest,"last7"]
    s["model"]="Gradient boosting" if use_ml else "Last 7 days"
    s["buffer_units"]=buffer
    s=s.merge(pd.read_csv(ROOT/"data/inventory_snapshot.csv"),on=KEY,validate="one_to_one")
    s["net_requirement"]=(s.forecast_7d+s.buffer_units-s.on_hand-s.confirmed_inbound).clip(lower=0)
    s["order_qty"]=(np.ceil(s.net_requirement/s.pack_size)*s.pack_size).astype(int)
    save(e,"holdout.csv");save(metrics,"metrics.csv");save(s,"replenishment.csv")
    fig,ax=plt.subplots(figsize=(10,4)); g=e[e.sku.eq("CF-001")&e.marketplace.eq("Marketplace A")].set_index("date").asfreq("D").reset_index()
    for c,n,color in [("target","Actual",DARK),("forecast","Boosting",BLUE),("baseline","Last 7 days",GOLD)]:ax.plot(g.date,g[c],label=n,color=color)
    ax.set_title("Seven-day demand forecast | CF-001 · A");ax.set_ylabel("Units / next 7 days");ax.legend(frameon=False);fig.autofmt_xdate();plot(fig,"forecast.png")
    fig,ax=plt.subplots(figsize=(9,5)); s=s.sort_values("order_qty");ax.barh(s.sku+" · "+s.marketplace.str[-1],s.order_qty,color=BLUE);ax.set_title("Replenishment recommendation");ax.set_xlabel("Units (pack of 12)");plot(fig,"replenishment.png")
    print(metrics.to_string(index=False));print("Selected:",s.model.iloc[0],"buffer",round(buffer,1),"units to reorder",s.order_qty.sum())
if __name__=="__main__":main()
