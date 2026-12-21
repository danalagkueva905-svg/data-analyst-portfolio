# Data dictionary

All records are synthetic and generated with seed 42. No real marketplace,
employer, customer, credential, or transaction data is present.

Grain: one date × SKU × marketplace; 8 SKUs, 2 fictional marketplaces,
365 days from January to December 2025 (5,840 records).
Currency: RUB, quantities: items.

| Column | Meaning |
|---|---|
| date | Calendar date |
| sku | Fictional product ID |
| marketplace | Fictional sales channel |
| category / weight_g | Coffee form and package weight |
| reference_price | Fixed SKU reference price (RUB) |
| price | Realized per-unit selling price (RUB) |
| competitor_price | Synthetic competitor price (RUB) |
| promo | Promotion flag |
| ad_index | Positive relative advertising intensity, not spend |
| available_units | Available units for the day |
| units_sold | Observed sales, capped by inventory |
| stockout | 1 if supply cap was reached; demand is censored |
| unit_cogs | Cost of goods per unit |
| commission_rate | Fraction of selling price |
| logistics_per_unit | Delivery cost per item |
| handling_per_unit | Other variable cost per item |

The simulation deliberately includes independent price variation, seasonality,
competition, advertising, promotions, product heterogeneity, and inventory caps.
It is a controlled teaching environment, not a claim about real coffee demand.
