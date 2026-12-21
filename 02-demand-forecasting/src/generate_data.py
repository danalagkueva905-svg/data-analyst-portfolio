from pathlib import Path
import numpy as np
import pandas as pd
from generate_base import generate
ROOT=Path(__file__).resolve().parents[1]
base=generate()
rng=np.random.default_rng(2026)
d=base.copy()
# Financial and ad fields are modeled extensions of the same fictional sales facts.
d['revenue']=(d.price*d.units_sold).round(2)
d['commission']=(d.revenue*d.commission_rate).round(2)
d['cogs']=d.units_sold*d.unit_cogs
d['logistics']=d.units_sold*d.logistics_per_unit
d['handling']=d.units_sold*d.handling_per_unit
d['impressions']=rng.poisson(7000*d.ad_index*(1+.18*d.promo))
d['clicks']=rng.binomial(d.impressions,np.clip(.035+.004*d.promo+rng.normal(0,.004,len(d)),.012,.065))
weak=(d.sku.eq('CF-001')&d.marketplace.eq('Marketplace B')) | (d.sku.eq('CF-003')&d.marketplace.eq('Marketplace B'))
very_weak=d.sku.eq('CF-001')&d.marketplace.eq('Marketplace B')
cr=np.where(weak,.045,.13)+.02*d.promo
d['ad_orders']=np.minimum(d.units_sold,rng.binomial(d.clicks,np.clip(cr,.01,.5)))
d['ad_spend']=(d.clicks*rng.uniform(3.5,8.5,len(d))*np.where(very_weak,4.5,np.where(weak,2.5,1))).round(2)
d['ad_revenue']=(d.ad_orders*d.price).round(2)
d['contribution']=(d.revenue-d.commission-d.cogs-d.logistics-d.handling-d.ad_spend).round(2)
d.to_csv(ROOT/'data/daily_sales.csv',index=False)
last=d.groupby(['sku','marketplace']).tail(1)
snap=last[['sku','marketplace']].copy()
snap['on_hand']=rng.integers(150,2600,len(snap));snap['confirmed_inbound']=rng.integers(0,650,len(snap))
snap['lead_days']=7;snap['pack_size']=12
snap.to_csv(ROOT/'data/inventory_snapshot.csv',index=False)
