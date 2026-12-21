from common import *
def classify(d):
    # Rank at SKU level across marketplaces; item crossing threshold belongs to previous class.
    r=d.groupby("sku",as_index=False)[["revenue","contribution","units_sold"]].sum().sort_values("revenue",ascending=False)
    r["revenue_share"]=r.revenue/r.revenue.sum()
    prev=r.revenue_share.cumsum()-r.revenue_share
    r["abc"]=np.select([prev<.80,prev<.95],["A","B"],default="C")
    week=d.assign(week=d.date.dt.to_period("W")).groupby(["sku","week"],as_index=False).agg(units=("units_sold","sum"),days=("date","nunique"),stockouts=("stockout","sum"))
    # Complete weeks only; exclude any stockout for demand variability.
    w=week[(week.days==7)&(week.stockouts==0)]
    v=w.groupby("sku").units.agg(["mean","std","count"]).reset_index()
    v["cv"]=v["std"]/v["mean"]
    r=r.merge(v[["sku","cv","count"]],on="sku",how="left")
    r["xyz"]=np.select([r["count"].fillna(0)<4,r.cv<=.15,r.cv<=.30],["U","X","Y"],default="Z")
    r["margin"]=r.contribution/r.revenue
    r["stockout_rate"]=r.sku.map(d.groupby("sku").stockout.mean())
    r["action"]=np.select([r.margin<.15,(r.abc=="A")&(r.stockout_rate>.03),r.abc=="C"],["Review unit economics","Protect availability","Review assortment depth"],default="Monitor")
    return r
def main():
    d=data();r=classify(d);save(r,"abc_xyz.csv")
    m=r.groupby(["abc","xyz"],as_index=False).agg(skus=("sku","count"),revenue=("revenue","sum"),contribution=("contribution","sum"));save(m,"matrix.csv")
    fig,ax=plt.subplots(figsize=(9,4.5));ax.bar(r.sku,r.revenue_share*100,color=[BLUE if x=="A" else GOLD if x=="B" else "#ACB9BE" for x in r.abc]);ax.set_ylabel("Revenue share (%)");ax2=ax.twinx();ax2.plot(r.sku,r.revenue_share.cumsum()*100,color=DARK,marker="o");ax2.set_ylabel("Cumulative share (%)");ax2.axhline(80,color=DARK,ls="--",alpha=.4);ax2.set_ylim(0,105);ax.set_title("Revenue concentration and ABC classification");
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE,label="Class A"),Patch(color=GOLD,label="Class B")],frameon=False,loc="lower right");plot(fig,"pareto.png")
    fig,ax=plt.subplots(figsize=(8,5));ax.scatter(r.revenue/1e6,r.margin*100,s=100,c=[BLUE if x=="A" else GOLD for x in r.abc]); 
    for _,x in r.iterrows():ax.annotate(x.sku,(x.revenue/1e6,x.margin*100),xytext=(4,4),textcoords="offset points",fontsize=9)
    ax.axhline(15,color=GOLD,ls="--");ax.set_xlabel("Annual revenue, RUB million");ax.set_ylabel("Contribution margin (%)");ax.set_title("Commercial portfolio: scale versus profitability");plot(fig,"portfolio.png")
    print(r[["sku","abc","xyz","revenue_share","margin","action"]].to_string(index=False));print("Top 2 share",round(r.revenue_share.head(2).sum()*100,2))
if __name__=="__main__":main()
