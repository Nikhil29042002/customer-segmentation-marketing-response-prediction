WITH rates AS (SELECT segment, AVG(1.0*y) AS conversion FROM customer_segments JOIN campaign_performance USING(record_id) GROUP BY segment)
SELECT *, RANK() OVER(ORDER BY conversion DESC) AS position FROM rates;
SELECT segment, AVG(balance) AS mean_balance, AVG(age) AS mean_age FROM customer_profiles JOIN customer_segments USING(record_id) GROUP BY segment;
SELECT segment,job,COUNT(*) AS records FROM customer_segments JOIN customer_profiles USING(record_id) GROUP BY segment,job HAVING COUNT(*)>=500;
SELECT segment,AVG(probability) AS mean_score FROM customer_segments JOIN customer_predictions USING(record_id) GROUP BY segment;
WITH ranked AS (SELECT record_id,segment,probability,ROW_NUMBER() OVER(PARTITION BY segment ORDER BY probability DESC,record_id) AS rn FROM customer_segments JOIN customer_predictions USING(record_id)) SELECT * FROM ranked WHERE rn<=10;
