-- Business question: What share of each acquisition cohort returned in each month?
WITH activity AS (SELECT DISTINCT customer_id,date_trunc('month',order_date)::DATE AS month
 FROM sales WHERE customer_id IS NOT NULL), firsts AS (SELECT customer_id,min(month) cohort FROM activity GROUP BY 1),
 sizes AS (SELECT cohort,count(*) cohort_size FROM firsts GROUP BY 1)
 SELECT f.cohort,date_diff('month',f.cohort,a.month) month_number,count(*) active_customers,
 s.cohort_size,count(*)*1.0/s.cohort_size retention
 FROM activity a JOIN firsts f USING(customer_id) JOIN sizes s ON f.cohort=s.cohort
 GROUP BY 1,2,s.cohort_size ORDER BY 1,2
