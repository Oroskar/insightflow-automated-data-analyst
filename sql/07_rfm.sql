-- Business question: Which identified customers need attention?
WITH scored AS (SELECT *, date_diff('day',last_order,(SELECT max(order_date) FROM sales)) recency_days FROM customers)
 SELECT *, CASE WHEN frequency>=3 AND recency_days<=90 THEN 'Loyal'
 WHEN recency_days>180 THEN 'At risk' WHEN frequency=1 THEN 'New / one-time' ELSE 'Returning' END segment
 FROM scored ORDER BY monetary DESC
