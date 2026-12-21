"""Demand estimation, chronological evaluation and contribution optimization."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

KEYS=["sku","marketplace"]
FEATURES=["log_price","promo","weekend","log_ad","log_competitor","sin_year","cos_year","trend"]
CUTOFF=pd.Timestamp("2025-10-01")

def prepare(df):
    d=df.copy()
    d["date"]=pd.to_datetime(d.date)
    d["log_price"]=np.log(d.price/d.reference_price)
    d["log_competitor"]=np.log(d.competitor_price/d.reference_price)
    d["log_ad"]=np.log(d.ad_index)
    d["weekend"]=(d.date.dt.dayofweek>=5).astype(int)
    t=(d.date-pd.Timestamp("2025-01-01")).dt.days
    d["sin_year"]=np.sin(2*np.pi*t/365)
    d["cos_year"]=np.cos(2*np.pi*t/365)
    d["trend"]=t/365
    return d

def fit_model(train, features=FEATURES):
    if (train.units_sold<=0).any():
        raise ValueError("Log-demand requires positive sales; use a count model for zero-heavy data.")
    X=train[features]
    y=np.log(train.units_sold)
    model=LinearRegression().fit(X,y)
    smear=float(np.exp(y-model.predict(X)).mean())
    return model,smear

def predict(model, smear, frame, features=FEATURES):
    return np.exp(model.predict(frame[features]))*smear

def elasticity_interval(train, seed=123, n_boot=200):
    """Resample calendar weeks to preserve within-week dependence; conditional percentile interval."""
    rng=np.random.default_rng(seed)
    groups=[g for _,g in train.groupby(train.date.dt.to_period("W"))]
    estimates=[]
    for _ in range(n_boot):
        sample=pd.concat([groups[i] for i in rng.integers(0,len(groups),len(groups))],ignore_index=True)
        model,_=fit_model(sample)
        estimates.append(model.coef_[0])
    return np.quantile(estimates,[.05,.95])

def contribution(price, demand, commission, cogs, logistics, handling):
    return demand*(price*(1-commission)-cogs-logistics-handling)

def recommend(model,smear,history,context):
    """Hold other demand drivers fixed. Optimize within +/-10% and observed train price support."""
    current=float(context.price.iloc[0])
    lo=max(current*.90,history.price.min())
    hi=min(current*1.10,history.price.max())
    # Context may be outside observed support: no recommendation, not silent extrapolation.
    if not lo<=current<=hi:
        return None
    candidates=np.unique(np.r_[np.linspace(lo,hi,101).round(2), current])
    candidates=candidates[(candidates>=lo-1e-8)&(candidates<=hi+1e-8)]
    scenarios=pd.concat([context]*len(candidates),ignore_index=True)
    scenarios["price"]=candidates
    scenarios["log_price"]=np.log(candidates/scenarios.reference_price)
    scenarios["demand"]=predict(model,smear,scenarios)
    scenarios["contribution"]=contribution(candidates,scenarios.demand,scenarios.commission_rate,
        scenarios.unit_cogs,scenarios.logistics_per_unit,scenarios.handling_per_unit)
    base=scenarios.loc[scenarios.price==current].iloc[0]
    best=scenarios.loc[scenarios.contribution.idxmax()]
    return dict(current_price=current,recommended_price=float(best.price),
        base_demand=float(base.demand),scenario_demand=float(best.demand),
        base_contribution=float(base.contribution),scenario_contribution=float(best.contribution),
        expected_change=float(best.contribution-base.contribution),
        price_floor=float(lo),price_ceiling=float(hi)), scenarios

def analyze(raw,n_boot=200):
    d=prepare(raw)
    clean=d[(d.stockout==0)&(d.units_sold>0)].copy()
    metrics=[]; preds=[]; recs=[]; curves={}
    for i,(key,g) in enumerate(clean.groupby(KEYS)):
        tr=g[g.date<CUTOFF]; te=g[g.date>=CUTOFF]
        model,smear=fit_model(tr)
        baseline_features=FEATURES[1:]
        bm,bs=fit_model(tr,baseline_features)
        pred=predict(model,smear,te)
        base=predict(bm,bs,te,baseline_features)
        err=np.abs(te.units_sold.to_numpy()-pred)
        lo,hi=elasticity_interval(tr,seed=100+i,n_boot=n_boot)
        metrics.append(dict(zip(KEYS,key),train_rows=len(tr),test_rows=len(te),
            elasticity=model.coef_[0],ci90_low=lo,ci90_high=hi,mae=err.mean(),
            wape=err.sum()/te.units_sold.sum(),
            baseline_wape=np.abs(te.units_sold.to_numpy()-base).sum()/te.units_sold.sum()))
        p=te[KEYS+["date","units_sold"]].copy()
        p["prediction"]=pred; p["baseline"]=base; preds.append(p)
        # Illustrative latest in-support context from holdout; no actual outcome used for optimization.
        context=te[(te.price>=tr.price.min())&(te.price<=tr.price.max())].tail(1)
        if len(context):
            result=recommend(model,smear,tr,context)
            if result:
                r,curve=result
                recs.append(dict(zip(KEYS,key),context_date=context.date.iloc[0],**r))
                curves[key]=curve
    return pd.DataFrame(metrics),pd.concat(preds,ignore_index=True),pd.DataFrame(recs),curves
