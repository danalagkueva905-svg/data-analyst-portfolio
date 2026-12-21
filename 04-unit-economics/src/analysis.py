from common import *
COSTS=["commission","cogs","logistics","handling","ad_spend"]
def summarize(d):
    r=d.groupby(KEY,as_index=False)[["units_sold","revenue",*COSTS,"contribution"]].sum()
    r["margin_pct"]=divide(r.contribution,r.revenue)
    r["contribution_per_unit"]=divide(r.contribution,r.units_sold)
    return r
def price_floor(d,target_margin=.20):
    r=d.groupby(KEY,as_index=False).agg(units=("units_sold","sum"),revenue=("revenue","sum"),commission=("commission","sum"),cogs=("cogs","sum"),logistics=("logistics","sum"),handling=("handling","sum"),ad_spend=("ad_spend","sum"))
    r["current_price"]=divide(r.revenue,r.units);r["fee_rate"]=divide(r.commission,r.revenue)
    r["variable_cost_per_unit"]=divide(r.cogs+r.logistics+r.handling+r.ad_spend,r.units)
    r["break_even"]=divide(r.variable_cost_per_unit,1-r.fee_rate)
    r["target_margin_price"]=divide(r.variable_cost_per_unit,1-r.fee_rate-target_margin)
    r["price_gap_pct"]=r.target_margin_price/r.current_price-1
    return r
def main():
    d=data();r=summarize(d);p=price_floor(d); save(r,"sku_pnl.csv");save(p,"price_thresholds.csv")
    m=d.assign(month=d.date.dt.to_period("M").astype(str)).groupby("month",as_index=False)[["revenue",*COSTS,"contribution"]].sum()
    m["margin_pct"]=m.contribution/m.revenue;save(m,"monthly_pnl.csv")
    s=p.copy();s["commission_stress_5pp"]=divide(s.variable_cost_per_unit,1-s.fee_rate-.05-.20);save(s,"fee_stress.csv")
    vals=[d.revenue.sum(),*[-d[k].sum() for k in COSTS],d.contribution.sum()]
    starts=[0]+list(np.cumsum(vals[:-1])[:-1])+[0]
    fig,ax=plt.subplots(figsize=(10,4.5)); labs=["Revenue","Commission","COGS","Logistics","Handling","Ads","Contribution"]
    ax.bar(labs,np.array(vals)/1e6,bottom=np.array(starts)/1e6,color=[BLUE]+[GOLD]*5+[DARK]);ax.set_title("Revenue-to-contribution bridge");ax.set_ylabel("RUB million");ax.tick_params(axis="x",rotation=20);plot(fig,"waterfall.png")
    fig,ax=plt.subplots(figsize=(9,5));r=r.sort_values("margin_pct");ax.barh(r.sku+" · "+r.marketplace.str[-1],r.margin_pct*100,color=BLUE);ax.axvline(20,color=GOLD,ls="--");ax.set_title("Contribution margin by product and marketplace");ax.set_xlabel("Margin, %");plot(fig,"margin.png")
    print("Revenue",round(d.revenue.sum()),"Contribution",round(d.contribution.sum()),"margin",round(d.contribution.sum()/d.revenue.sum()*100,2))
    print("Segments below 20% target:",int((r.margin_pct<.2).sum()))
if __name__=="__main__":main()
