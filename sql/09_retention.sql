-- Business question: What share of last calendar month's known customers purchased again?
WITH activity AS (
 SELECT DISTINCT customer_id,date_trunc('month',order_date)::DATE AS month
 FROM sales WHERE customer_id IS NOT NULL AND purchase
), base AS (
 SELECT month,count(*) customers FROM activity GROUP BY month
), calendar AS (
 SELECT unnest(generate_series(date_trunc('month',min(order_date)),
 date_trunc('month',max(order_date)),INTERVAL '1 month'))::DATE AS month FROM sales
), retained AS (
 SELECT a.month,count(*) retained_customers FROM activity a JOIN activity b
 ON a.customer_id=b.customer_id AND a.month=b.month+INTERVAL '1 month' GROUP BY 1
)
SELECT c.month,coalesce(r.retained_customers,0) retained_customers,p.customers previous_customers,
 coalesce(r.retained_customers,0)*1.0/nullif(p.customers,0) retention_rate
FROM calendar c LEFT JOIN base p ON c.month=p.month+INTERVAL '1 month'
LEFT JOIN retained r ON c.month=r.month ORDER BY c.month
