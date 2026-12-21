from common import *
def simulate(d,seed=77):
    rng=np.random.default_rng(seed)
    ref=d.groupby(KEY,as_index=False).agg(price=("reference_price","first"),commission=("commission_rate","first"),cogs=("unit_cogs","first"),logistics=("logistics_per_unit","first"),handling=("handling_per_unit","first"),base=("units_sold","mean"),ad=("ad_spend","mean"))
    rows=[]
    # 4 two-week blocks; match weekday within each block, randomize exactly one treated day.
    for ix,r in ref.iterrows():
        beta=-1.2-.22*int(r.sku[-1])
        for block in range(4):
            for weekday in range(7):
                assignment=rng.integers(0,2)
                pair=f"{r.sku}|{r.marketplace}|{block}|{weekday}"
                for k in range(2):
                    dt=pd.Timestamp("2026-01-05")+pd.Timedelta(days=block*14+weekday+7*k)
                    treat=int(k==assignment)
                    p=r.price*(1+.05*treat)
                    mu=r.base*(p/r.price)**beta*(1+.10*(weekday>=5))*(1+.025*block)
                    units=rng.poisson(mu)
                    profit=units*(p*(1-r.commission)-r.cogs-r.logistics-r.handling)-r.ad
                    rows.append(dict(sku=r.sku,marketplace=r.marketplace,pair=pair,date=dt,treatment=treat,price=p,units=units,contribution=profit))
    return pd.DataFrame(rows)
def evaluate(e,seed=88):
    wide=e.pivot(index=KEY+["pair"],columns="treatment",values=["contribution","units"])
    delta=wide["contribution"][1]-wide["contribution"][0]
    rng=np.random.default_rng(seed); x=delta.to_numpy()
    # Shuffle treatment labels within matched pairs under sharp null.
    null=(rng.choice([-1,1],size=(5000,len(x)))*x).mean(axis=1)
    p=(1+(np.abs(null)>=abs(x.mean())).sum())/(1+len(null))
    # Resample SKU × marketplace clusters, preserving all blocks per cluster.
    clusters=delta.groupby(level=[0,1]).mean().to_numpy()
    bs=rng.choice(clusters,size=(5000,len(clusters)),replace=True).mean(axis=1)
    lo,hi=np.quantile(bs,[.025,.975])
    return pd.DataFrame([dict(pairs=len(delta),clusters=len(clusters),contribution_diff=x.mean(),ci_low=lo,ci_high=hi,p_value=p,unit_diff=(wide["units"][1]-wide["units"][0]).mean(),control_contribution=e[e.treatment==0].contribution.mean(),treated_contribution=e[e.treatment==1].contribution.mean())]),delta,null
def did_demo(d,seed=111):
    # Independent observational example: fixed SKU-market group treated after a cutoff.
    rng=np.random.default_rng(seed)
    ref=d.groupby(KEY,as_index=False).revenue.mean()
    rows=[]
    for i,r in ref.iterrows():
        treated=int(i%2==0)
        for week in range(12):
            post=int(week>=6)
            y=r.revenue*.10 + 100*week + 700*treated*post+rng.normal(0,180)
            rows.append(dict(sku=r.sku,marketplace=r.marketplace,week=week,treated=treated,post=post,outcome=y))
    e=pd.DataFrame(rows);g=e.groupby(["treated","post"]).outcome.mean()
    effect=(g[1,1]-g[1,0])-(g[0,1]-g[0,0])
    pre=e[e.post.eq(0)].assign(placebo=lambda x:(x.week>=3).astype(int)).groupby(["treated","placebo"]).outcome.mean()
    placebo=(pre[1,1]-pre[1,0])-(pre[0,1]-pre[0,0])
    return e,pd.DataFrame([dict(did_effect=effect,pre_period_placebo=placebo)])
def main():
    d=data();e=simulate(d);r,delta,null=evaluate(e);save(e,"switchback_data.csv");save(r,"switchback_effect.csv")
    row=r.iloc[0];di,dr=did_demo(d);save(di,"did_data.csv");save(dr,"did_estimate.csv")
    fig,ax=plt.subplots(figsize=(8,4.5));ax.hist(null,bins=35,color="#A3CED1",edgecolor="white");ax.axvline(row.contribution_diff,color=GOLD,lw=2,label="Observed effect");ax.axvline(-row.contribution_diff,color=GOLD,lw=1,ls="--");ax.set_title("Paired randomization test | sharp null");ax.set_xlabel("Mean contribution difference, RUB / segment-day");ax.legend(frameon=False);plot(fig,"randomization.png")
    fig,ax=plt.subplots(figsize=(8,4.5));means=di.groupby(["week","treated"]).outcome.mean().unstack();ax.plot(means.index,means[0],marker="o",label="Control",color=BLUE);ax.plot(means.index,means[1],marker="o",label="Treated",color=GOLD);ax.axvline(5.5,color=DARK,ls="--",label="Intervention");ax.legend(frameon=False);ax.set_title("Difference-in-differences demonstration");ax.set_ylabel("Mean synthetic outcome");ax.set_xlabel("Week");plot(fig,"did.png")
    print(r.to_string(index=False));print(dr.to_string(index=False))
if __name__=="__main__":main()
