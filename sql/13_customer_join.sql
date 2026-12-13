-- Business question: How do customer segments contribute to revenue without multiplying rows?
SELECT CASE WHEN c.frequency>1 THEN 'Repeat customer' WHEN c.frequency=1 THEN 'One-time customer' ELSE 'Unidentified' END customer_type,
 sum(s.revenue) revenue,count(DISTINCT s.order_id) FILTER(WHERE s.purchase) orders FROM sales s LEFT JOIN customers c USING(customer_id)
 GROUP BY 1 ORDER BY revenue DESC
