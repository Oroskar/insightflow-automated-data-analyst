-- Business question: Which categories produce revenue and margin?
SELECT category,sum(revenue) revenue,count(DISTINCT order_id) FILTER(WHERE purchase) orders,
 CASE WHEN count(*) FILTER(WHERE unit_cost IS NULL)=0 THEN sum(profit) END gross_profit,
 CASE WHEN count(*) FILTER(WHERE unit_cost IS NULL)=0 THEN sum(profit)/nullif(sum(revenue),0) END margin
 FROM sales GROUP BY category ORDER BY revenue DESC
