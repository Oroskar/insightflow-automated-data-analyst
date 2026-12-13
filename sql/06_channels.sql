-- Business question: How does the sales channel mix compare?
SELECT channel,sum(revenue) revenue,count(DISTINCT order_id) FILTER(WHERE purchase) orders,
 sum(revenue)/nullif(count(DISTINCT order_id) FILTER(WHERE purchase),0) aov FROM sales GROUP BY channel ORDER BY revenue DESC
