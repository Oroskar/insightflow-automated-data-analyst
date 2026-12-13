-- Business question: What share of each cohort purchased in each observable month?
-- Observable months without activity are 0; future months are absent.
WITH activity AS (
 SELECT DISTINCT customer_id,date_trunc('month',order_date)::DATE AS month
 FROM sales WHERE customer_id IS NOT NULL AND purchase
), firsts AS (
 SELECT customer_id,min(month) cohort FROM activity GROUP BY 1
), sizes AS (
 SELECT cohort,count(*) cohort_size FROM firsts GROUP BY 1
), grid AS (
 SELECT s.*,unnest(generate_series(cohort,
 (SELECT date_trunc('month',max(order_date)) FROM sales),INTERVAL '1 month'))::DATE AS month
 FROM sizes s
), active_counts AS (
 SELECT f.cohort,a.month,count(*) active_customers FROM activity a
 JOIN firsts f USING(customer_id) GROUP BY 1,2
)
SELECT g.cohort,date_diff('month',g.cohort,g.month) month_number,
 coalesce(a.active_customers,0) active_customers,g.cohort_size,
 coalesce(a.active_customers,0)*1.0/g.cohort_size retention
FROM grid g LEFT JOIN active_counts a ON g.cohort=a.cohort AND g.month=a.month
ORDER BY 1,2
