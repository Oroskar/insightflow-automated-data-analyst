-- Business question: Which category has the highest recorded returned-unit share?
SELECT category,sum(CASE WHEN returned THEN quantity ELSE 0 END) returned_units,
 sum(quantity) recorded_units,sum(CASE WHEN returned THEN quantity ELSE 0 END)/nullif(sum(quantity),0) return_rate
 FROM sales GROUP BY category ORDER BY return_rate DESC,category
