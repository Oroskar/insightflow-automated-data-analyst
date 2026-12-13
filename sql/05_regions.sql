-- Business question: Where is revenue generated?
SELECT region,sum(revenue) revenue,count(DISTINCT order_id) orders FROM sales GROUP BY region ORDER BY revenue DESC
