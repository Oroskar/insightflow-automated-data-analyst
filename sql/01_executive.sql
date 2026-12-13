-- Business question: What is the overall commercial performance?
SELECT COALESCE(sum(revenue),0) revenue, count(DISTINCT order_id) FILTER(WHERE purchase) orders,
 count(DISTINCT customer_id) FILTER(WHERE purchase) customers,
 CASE WHEN count(*)>0 AND count(*) FILTER(WHERE unit_cost IS NULL)=0 THEN sum(profit) END gross_profit,
 CASE WHEN count(*) FILTER(WHERE unit_cost IS NULL)=0 THEN sum(profit)/nullif(sum(revenue),0) END margin,
 sum(revenue)/nullif(count(DISTINCT order_id) FILTER(WHERE purchase),0) aov,
 sum(CASE WHEN returned THEN quantity ELSE 0 END)/nullif(sum(quantity),0) return_rate,
 (SELECT count(*) FILTER(WHERE frequency>1)*1.0/nullif(count(*),0) FROM customers) repeat_rate,
 count(*) FILTER(WHERE customer_id IS NOT NULL)*1.0/nullif(count(*),0) customer_coverage,
 count(unit_cost)*1.0/nullif(count(*),0) cost_coverage
 FROM sales
