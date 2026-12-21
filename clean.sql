-- M1: cleaning
CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE OR REPLACE TABLE dedup AS
SELECT DISTINCT order_id, customer_id, store_id,
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)
    + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ist,
  status, gmv, discount, delivery_fee, promised_minutes, delivered_minutes
FROM raw WHERE NOT is_test;
CREATE OR REPLACE TABLE orders AS
WITH r AS (SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refund
           FROM dedup WHERE status='REFUNDED' GROUP BY 1)
SELECT d.*, coalesce(r.refund,0) AS refund, hour(ist) AS hr,
  CASE WHEN hour(ist)<4 THEN 'night' ELSE 'day' END AS seg,
  ist>=TIMESTAMP '2026-09-28' AS post, date_diff('day',DATE '2026-08-03',CAST(ist AS DATE))//7+1 AS week
FROM dedup d LEFT JOIN r USING(order_id) WHERE d.status='DELIVERED';
CREATE OR REPLACE TABLE exp AS SELECT * FROM 'experiment_assignment.csv';
CREATE OR REPLACE TABLE stores AS SELECT * FROM 'stores.csv';
CREATE OR REPLACE TABLE rider AS SELECT * FROM 'cost_rider_by_hour.csv';
-- night store cost: 2300 x night stores x 56 nights (empty nights included), spread over city night orders
CREATE OR REPLACE TABLE fixed AS SELECT city, count(*)*56*2300 AS cost FROM stores WHERE night_enabled GROUP BY city;
CREATE OR REPLACE TABLE fact AS
WITH n AS (SELECT city, count(*) AS n FROM orders WHERE post AND seg='night' GROUP BY city)
SELECT o.*, e.experiment_group AS grp, 0.22*(gmv-discount)+delivery_fee AS net_rev,
  rider_cost_per_order AS rider_cost, 7 AS packaging,
  CASE WHEN post AND seg='night' THEN f.cost/n.n ELSE 0 END AS store_cost
FROM orders o JOIN rider ON rider.hour=o.hr JOIN fixed f USING(city) JOIN n USING(city)
LEFT JOIN exp e USING(customer_id);
