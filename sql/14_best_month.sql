-- Business question: Which observed month has the highest net revenue?
SELECT date_trunc('month',order_date)::DATE AS month,sum(revenue) revenue FROM sales GROUP BY 1 ORDER BY revenue DESC,month LIMIT 1
