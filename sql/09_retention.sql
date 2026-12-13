-- Business question: What share of last month's identified customers returned?
WITH activity AS (SELECT DISTINCT customer_id,date_trunc('month',order_date)::DATE AS month FROM sales WHERE customer_id IS NOT NULL),
 base AS (SELECT month,count(*) customers FROM activity GROUP BY month), retained AS (
 SELECT a.month,count(*) retained_customers FROM activity a JOIN activity b ON a.customer_id=b.customer_id AND a.month=b.month+INTERVAL '1 month' GROUP BY 1)
 SELECT b.month,coalesce(r.retained_customers,0) retained_customers,p.customers previous_customers,
 coalesce(r.retained_customers,0)*1.0/nullif(p.customers,0) retention_rate
 FROM base b LEFT JOIN base p ON b.month=p.month+INTERVAL '1 month' LEFT JOIN retained r ON b.month=r.month ORDER BY b.month
