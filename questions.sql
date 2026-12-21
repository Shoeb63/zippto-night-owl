-- Q1
SELECT count(*) AS delivered FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM fact WHERE post GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg((seg='night')::INT),2) AS night_pct FROM fact WHERE post;
-- Q4
SELECT seg, round(avg(gmv),2) AS aov FROM fact WHERE post GROUP BY 1;
-- Q5
SELECT seg, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time FROM fact WHERE post GROUP BY 1;
-- Q6
SELECT seg, round(avg(net_rev-rider_cost-packaging-store_cost),2) AS cm FROM fact WHERE post GROUP BY 1;
-- Q7
SELECT city, round(avg(net_rev-rider_cost-packaging-store_cost),2) AS cm FROM fact WHERE post AND seg='night' GROUP BY 1 ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::INT),2) AS repeat_pct FROM (SELECT customer_id, count(*) n FROM fact WHERE post AND seg='night' GROUP BY 1);
-- Q9
SELECT seg, round(100*sum(refund)/sum(gmv),2) AS refund_pct FROM fact WHERE post GROUP BY 1;
-- Q10
SELECT count(*)-count(DISTINCT (order_id,status)) AS dup_rows FROM raw WHERE NOT is_test;
-- Q11
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH u AS (SELECT e.customer_id, experiment_group g, count(f.order_id) n FROM exp e
  LEFT JOIN fact f ON f.customer_id=e.customer_id AND f.post AND f.seg='night' GROUP BY 1,2),
a AS (SELECT g, avg(n) m FROM u GROUP BY 1)
SELECT f.m AS free, c.m AS control, round(100*(f.m/c.m-1),2) AS lift_pct FROM a f, a c WHERE f.g='free_delivery' AND c.g='control';
