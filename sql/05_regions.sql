-- Business question: Where is revenue generated?
SELECT region,sum(revenue) revenue,count(DISTINCT order_id) FILTER(WHERE purchase) orders FROM sales GROUP BY region ORDER BY revenue DESC
