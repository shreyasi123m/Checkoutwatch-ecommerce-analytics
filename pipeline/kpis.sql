-- One row per day and payment method. Each session has at most one attempt.
WITH totals AS (
 SELECT day, sum(sessions) visits, sum(attempts) tries,
        sum(paid) orders, sum(timeouts) errors
 FROM funnel GROUP BY day
), rates AS (
 SELECT *, 1.0*orders/nullif(visits,0) conversion,
           1.0*orders/nullif(tries,0) payment,
           1.0*tries/nullif(visits,0) attempt_rate
 FROM totals
)
SELECT *, CASE WHEN visits<1000 OR tries<100 THEN 'review volume'
               WHEN conversion<0.04 OR payment<0.85 THEN 'below floor'
               ELSE 'above or at floor' END AS business_rule
FROM rates ORDER BY day;
