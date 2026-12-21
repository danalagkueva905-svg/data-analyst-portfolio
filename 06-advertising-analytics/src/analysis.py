from common import *
def aggregate(d):
    r=d.groupby(KEY,as_index=False)[["impressions","clicks","ad_orders","ad_spend","ad_revenue","revenue","units_sold","commission","cogs","logistics","handling","contribution"]].sum()
    r["ctr"]=divide(r.clicks,r.impressions);r["cpc"]=divide(r.ad_spend,r.clicks);r["cr"]=divide(r.ad_orders,r.clicks);r["cpa"]=divide(r.ad_spend,r.ad_orders)
    r["drr"]=divide(r.ad_spend,r.ad_revenue);r["tacos"]=divide(r.ad_spend,r.revenue);r["roas"]=divide(r.ad_revenue,r.ad_spend)
    r["pre_ad_margin"]=divide(r.revenue-r.commission-r.cogs-r.logistics-r.handling,r.revenue)
    r["break_even_drr"]=r.pre_ad_margin
    # Attribution-based profitability proxy, not incrementality.
    r["attributed_contribution_proxy"]=r.ad_revenue*r.pre_ad_margin-r.ad_spend
    r["action"]=np.select([r.drr>r.break_even_drr,r.cr<.10],["Review cost and attribution","Review conversion"],default="Monitor / test incrementality")
    return r
def main():
    d=data();r=aggregate(d);save(r,"sku_ad_kpis.csv")
    monthly=d.assign(month=d.date.dt.to_period("M").astype(str)).groupby("month",as_index=False)[["ad_spend","ad_revenue","revenue"]].sum()
    monthly["drr"]=monthly.ad_spend/monthly.ad_revenue;monthly["tacos"]=monthly.ad_spend/monthly.revenue;save(monthly,"monthly_ads.csv")
    fig,ax=plt.subplots(figsize=(10,4));ax.plot(monthly.month,monthly.drr*100,color=BLUE,marker="o",label="Attributed DRR");ax.plot(monthly.month,monthly.tacos*100,color=GOLD,marker="o",label="Total sales ad share");ax.legend(frameon=False);ax.set_ylabel("%");ax.set_title("Advertising efficiency over time");ax.tick_params(axis="x",rotation=40);plot(fig,"efficiency.png")
    fig,ax=plt.subplots(figsize=(8,5));r=r.sort_values("drr");labels=r.sku+" · "+r.marketplace.str[-1];ax.barh(labels,r.drr*100,color=BLUE,label="DRR");ax.scatter(r.break_even_drr*100,labels,c=GOLD,marker="|",s=130,label="Break-even proxy");ax.legend(frameon=False);ax.set_xlabel("% of attributed revenue");ax.set_title("Advertising cost vs contribution threshold");plot(fig,"sku_drr.png")
    print("Spend",round(d.ad_spend.sum()),"Attributed DRR",round(d.ad_spend.sum()/d.ad_revenue.sum()*100,2));print(r[["sku","marketplace","drr","cpa","action"]].to_string(index=False))
if __name__=="__main__":main()
