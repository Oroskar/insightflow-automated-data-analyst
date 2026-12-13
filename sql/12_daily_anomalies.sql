-- Business question: Which observed sales days differ from the prior seven observed days?
WITH daily AS (SELECT order_date::DATE AS day,sum(revenue) revenue FROM sales GROUP BY 1),
 baseline AS (SELECT *,avg(revenue) OVER w prior_mean,stddev_samp(revenue) OVER w prior_std,count(*) OVER w prior_days
 FROM daily WINDOW w AS (ORDER BY day ROWS BETWEEN 7 PRECEDING AND 1 PRECEDING))
 SELECT *,CASE WHEN prior_days=7 AND abs(revenue-prior_mean)>3*greatest(coalesce(prior_std,0),1) THEN 1 ELSE 0 END unusual
 FROM baseline ORDER BY day
