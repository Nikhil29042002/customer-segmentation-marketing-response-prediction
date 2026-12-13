SELECT strategy,fraction,100.0*(contribution-cost)/NULLIF(cost,0) AS estimated_roi FROM marketing_simulation;
SELECT strategy,MAX(profit) AS peak_profit FROM marketing_simulation GROUP BY strategy;
SELECT fraction,strategy,cpa,DENSE_RANK() OVER(PARTITION BY fraction ORDER BY cpa) AS efficiency FROM marketing_simulation;
SELECT campaign,SUM(y) AS subscriptions, SUM(campaign) AS calls,1.0*SUM(y)/SUM(campaign) AS subscriptions_per_call FROM campaign_performance GROUP BY campaign;
WITH scores AS (SELECT record_id, NTILE(10) OVER(ORDER BY probability DESC,record_id) AS bucket FROM customer_predictions) SELECT bucket, AVG(1.0*y) AS conversion,COUNT(*) AS records FROM scores JOIN campaign_performance USING(record_id) GROUP BY bucket ORDER BY bucket;
