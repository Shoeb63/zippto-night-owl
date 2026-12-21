# Answer table
## Q1
```sql
SELECT count(*) AS delivered FROM orders;
```
```
 delivered
    316981
```
## Q2
```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM fact WHERE post GROUP BY 1 ORDER BY 2 DESC;
```
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
## Q3
```sql
SELECT round(100*avg((seg='night')::INT),2) AS night_pct FROM fact WHERE post;
```
```
 night_pct
     16.89
```
## Q4
```sql
SELECT seg, round(avg(gmv),2) AS aov FROM fact WHERE post GROUP BY 1;
```
```
  seg    aov
  day 575.30
night 475.08
```
## Q5
```sql
SELECT seg, round(100*avg((delivered_minutes<=promised_minutes)::INT),2) AS on_time FROM fact WHERE post GROUP BY 1;
```
```
  seg  on_time
  day    66.58
night    80.31
```
## Q6
```sql
SELECT seg, round(avg(net_rev-rider_cost-packaging-store_cost),2) AS cm FROM fact WHERE post GROUP BY 1;
```
```
  seg     cm
  day  97.17
night -21.52
```
## Q7
```sql
SELECT city, round(avg(net_rev-rider_cost-packaging-store_cost),2) AS cm FROM fact WHERE post AND seg='night' GROUP BY 1 ORDER BY 2;
```
```
     city     cm
Hyderabad -52.14
 Gurugram -50.65
   Mumbai  -9.41
Bengaluru  -1.77
```
## Q8
```sql
SELECT round(100*avg((n>=2)::INT),2) AS repeat_pct FROM (SELECT customer_id, count(*) n FROM fact WHERE post AND seg='night' GROUP BY 1);
```
```
 repeat_pct
      85.72
```
## Q9
```sql
SELECT seg, round(100*sum(refund)/sum(gmv),2) AS refund_pct FROM fact WHERE post GROUP BY 1;
```
```
  seg  refund_pct
  day        1.81
night        2.72
```
## Q10
```sql
SELECT count(*)-count(DISTINCT (order_id,status)) AS dup_rows FROM raw WHERE NOT is_test;
```
```
 dup_rows
     3685
```
## Q11
```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```
```
 utc_rows
   102224
```
## Q12
```sql
WITH u AS (SELECT e.customer_id, experiment_group g, count(f.order_id) n FROM exp e
  LEFT JOIN fact f ON f.customer_id=e.customer_id AND f.post AND f.seg='night' GROUP BY 1,2),
a AS (SELECT g, avg(n) m FROM u GROUP BY 1)
SELECT f.m AS free, c.m AS control, round(100*(f.m/c.m-1),2) AS lift_pct FROM a f, a c WHERE f.g='free_delivery' AND c.g='control';
```
```
    free  control  lift_pct
0.746706 0.650129     14.85
```