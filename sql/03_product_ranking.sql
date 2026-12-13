-- Business question: Which products contribute most revenue?
SELECT product_id, min(product_name) product_name, sum(revenue) revenue,
 sum(quantity) units, DENSE_RANK() OVER(ORDER BY sum(revenue) DESC) revenue_rank
 FROM sales GROUP BY product_id ORDER BY revenue DESC, product_id
