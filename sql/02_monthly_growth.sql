-- Business question: How does net revenue change across calendar months?
WITH monthly AS (
 SELECT date_trunc('month',order_date)::DATE AS month, sum(revenue) revenue,
 count(DISTINCT order_id) FILTER(WHERE purchase) orders, count(DISTINCT customer_id) FILTER(WHERE purchase) customer_count,
 CASE WHEN count(*) FILTER(WHERE unit_cost IS NULL)=0 THEN sum(profit)/nullif(sum(revenue),0) END margin,
 sum(CASE WHEN returned THEN quantity ELSE 0 END)/nullif(sum(quantity),0) return_rate
 FROM sales GROUP BY 1), calendar AS (
 SELECT unnest(generate_series(min(month),max(month),INTERVAL '1 month'))::DATE AS month FROM monthly),
 filled AS (SELECT c.month, coalesce(m.revenue,0) revenue,coalesce(m.orders,0) orders,
 coalesce(m.customer_count,0) customer_count,m.margin,m.return_rate FROM calendar c LEFT JOIN monthly m USING(month))
 SELECT *, revenue/nullif(lag(revenue) OVER(ORDER BY month),0)-1 growth_pct FROM filled ORDER BY month
