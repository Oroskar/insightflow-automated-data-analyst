-- Business question: Which identified customers made the most distinct orders?
SELECT customer_id,frequency,monetary FROM customers ORDER BY frequency DESC,customer_id LIMIT 20
