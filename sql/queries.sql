-- Vantage business questions, answered in SQL.
-- Each query starts with "-- name: <file_name>" so build_database.py can run it
-- and save the result to powerbi/<file_name>.csv

-- name: risk_summary
-- How many customers are at each risk level, and how much money is at stake?
SELECT
    risk_level,
    COUNT(*)                              AS customers,
    ROUND(AVG(churn_probability) * 100, 1) AS avg_chance_of_leaving_pct,
    ROUND(SUM(money_at_risk), 2)          AS money_at_risk
FROM customers
GROUP BY risk_level
ORDER BY money_at_risk DESC;

-- name: money_at_risk_by_reason
-- Which warning signs are tied to the most money at risk?
SELECT
    r.reason,
    COUNT(DISTINCT r.customer_id)  AS customers_affected,
    ROUND(SUM(c.money_at_risk), 2) AS money_at_risk
FROM customer_reasons r
JOIN customers c ON c.customer_id = r.customer_id
WHERE c.risk_level IN ('High', 'Medium')
GROUP BY r.reason
ORDER BY money_at_risk DESC;

-- name: students_vs_workers
-- Do students leave more than young workers?
SELECT
    CASE WHEN is_student = 1 THEN 'Student' ELSE 'Non-student' END AS segment,
    COUNT(*)                               AS customers,
    ROUND(AVG(churned) * 100, 1)           AS actual_churn_rate_pct,
    ROUND(AVG(avg_balance), 2)             AS avg_balance
FROM customers
GROUP BY segment;

-- name: direct_deposit_effect
-- How much does keeping someone's paycheck matter?
SELECT
    CASE WHEN paycheck_direct_deposit = 1 THEN 'Paycheck deposited here' ELSE 'Paycheck goes elsewhere' END AS paycheck,
    COUNT(*)                     AS customers,
    ROUND(AVG(churned) * 100, 1) AS actual_churn_rate_pct
FROM customers
GROUP BY paycheck;

-- name: churn_by_age
-- Which ages are most at risk?
SELECT
    age,
    COUNT(*)                               AS customers,
    ROUND(AVG(churn_probability) * 100, 1) AS avg_chance_of_leaving_pct,
    ROUND(SUM(money_at_risk), 2)           AS money_at_risk
FROM customers
GROUP BY age
ORDER BY age;

-- name: offer_plan
-- If the bank runs each retention offer, how many people and dollars does it cover?
SELECT
    suggested_offer,
    COUNT(*)                       AS customers_to_contact,
    ROUND(SUM(money_at_risk), 2)   AS money_at_risk_covered
FROM customers
WHERE risk_level = 'High'
GROUP BY suggested_offer
ORDER BY money_at_risk_covered DESC;

-- name: top_25_call_list
-- The 25 customers to call first.
SELECT
    customer_id, name, age, risk_level,
    ROUND(churn_probability * 100) AS chance_of_leaving_pct,
    money_at_risk, suggested_offer
FROM customers
ORDER BY money_at_risk DESC
LIMIT 25;
