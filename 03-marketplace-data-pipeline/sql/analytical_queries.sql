-- PostgreSQL: monthly SKU revenue, rank and rolling sum of daily revenue.
WITH daily AS (
  SELECT date::date AS sale_date, sku, marketplace, revenue, contribution
  FROM core.sales
), monthly AS (
  SELECT date_trunc('month', sale_date) AS month, sku, marketplace,
         SUM(revenue) AS revenue, SUM(contribution) AS contribution
  FROM daily GROUP BY 1,2,3
)
SELECT *, DENSE_RANK() OVER (PARTITION BY month, marketplace ORDER BY revenue DESC) AS revenue_rank,
       contribution/NULLIF(revenue,0) AS contribution_margin
FROM monthly ORDER BY month, marketplace, revenue_rank;

SELECT date::date AS sale_date, marketplace, revenue,
       SUM(revenue) OVER(PARTITION BY marketplace ORDER BY date::date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW) AS trailing_7d_revenue
FROM mart.daily_sales ORDER BY marketplace, sale_date;
