SELECT record_id,probability FROM customer_predictions WHERE probability >= 0.5 ORDER BY probability DESC LIMIT 100;
SELECT job, AVG(balance) AS mean_balance FROM customer_profiles GROUP BY job HAVING AVG(balance)>(SELECT AVG(balance) FROM customer_profiles);
SELECT CASE WHEN balance<0 THEN 'Overdrawn' ELSE 'Nonnegative' END AS status,AVG(1.0*y) AS response FROM customer_profiles JOIN campaign_performance USING(record_id) GROUP BY 1;
SELECT month_number,contact,COUNT(*) AS volume, AVG(1.0*y) AS response FROM campaign_performance GROUP BY month_number,contact ORDER BY month_number;
SELECT decile,AVG(probability) AS expected,AVG(1.0*y) AS observed FROM customer_predictions JOIN campaign_performance USING(record_id) GROUP BY decile ORDER BY decile;
