-- Business question: How are discounts associated with sales? Not a causal estimate.
SELECT CASE WHEN discount=0 THEN 'No discount' WHEN discount<=0.1 THEN 'Up to 10%' ELSE 'Above 10%' END discount_band,
 count(*) lines,sum(revenue) revenue,avg(quantity) mean_units_per_line,
 sum(booked_revenue)/nullif(sum(quantity),0) booked_unit_value
 FROM sales GROUP BY 1 ORDER BY 1
