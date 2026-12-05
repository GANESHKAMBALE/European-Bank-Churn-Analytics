USE european_bank_analytics;

-- Q1. Total customers
SELECT COUNT(*) AS total_customers
FROM customers;

-- Q2. Churned and retained customers
SELECT
    SUM(CASE WHEN Exited = 1 THEN 1 ELSE 0 END) AS churned_customers,
    SUM(CASE WHEN Exited = 0 THEN 1 ELSE 0 END) AS retained_customers
FROM customers;

-- Q3. Overall churn rate (KPI 1)
SELECT ROUND(AVG(Exited) * 100, 2) AS overall_churn_rate
FROM customers;

-- Q4. Geography churn + Geographic Risk Index (KPI 2 and KPI 4)
SELECT
    Geography,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate,
    ROUND(AVG(Exited) / (SELECT AVG(Exited) FROM customers), 2) AS geographic_risk_index
FROM customers
GROUP BY Geography
ORDER BY churn_rate DESC;

-- Q5. Active vs inactive churn (KPI 5)
SELECT
    ActivityStatus,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY ActivityStatus;

-- Q6. Age group churn
SELECT
    AgeGroup,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY AgeGroup
ORDER BY churn_rate DESC;

-- Q7. Gender churn
SELECT
    Gender,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY Gender;

-- Q8. Number of products churn
SELECT
    NumOfProducts,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY NumOfProducts
ORDER BY NumOfProducts;

-- Q9. Balance segment churn
SELECT
    BalanceSegment,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY BalanceSegment
ORDER BY churn_rate DESC;

-- Q10. Credit score segment churn
SELECT
    CreditSegment,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY CreditSegment;

-- Q11. Tenure segment churn
SELECT
    TenureSegment,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY TenureSegment;

-- Q12. High-Value Churn Ratio (KPI 3)
SELECT
    SUM(HighValue) AS high_value_customers,
    SUM(CASE WHEN HighValue = 1 AND Exited = 1 THEN 1 ELSE 0 END) AS high_value_churned,
    ROUND(
        SUM(CASE WHEN HighValue = 1 AND Exited = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(Exited), 2
    ) AS high_value_churn_ratio,
    ROUND(
        SUM(CASE WHEN HighValue = 1 AND Exited = 1 THEN 1 ELSE 0 END) * 100.0 / SUM(HighValue), 2
    ) AS churn_rate_inside_high_value
FROM customers;

-- Q13. Highest-risk combined segments: Age group + Activity
SELECT
    AgeGroup,
    ActivityStatus,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY AgeGroup, ActivityStatus
HAVING COUNT(*) >= 100
ORDER BY churn_rate DESC
LIMIT 10;

-- Q14. Highest-risk combined segments: Geography + Age group
SELECT
    Geography,
    AgeGroup,
    COUNT(*) AS total_customers,
    SUM(Exited) AS churned_customers,
    ROUND(AVG(Exited) * 100, 2) AS churn_rate
FROM customers
GROUP BY Geography, AgeGroup
HAVING COUNT(*) >= 100
ORDER BY churn_rate DESC
LIMIT 10;

-- Q15. Revenue risk: balance held by churned customers
SELECT
    ROUND(SUM(Balance), 0) AS total_balance,
    ROUND(SUM(CASE WHEN Exited = 1 THEN Balance ELSE 0 END), 0) AS balance_of_churned,
    ROUND(SUM(CASE WHEN Exited = 1 THEN Balance ELSE 0 END) * 100.0 / SUM(Balance), 2) AS pct_of_balance_lost,
    ROUND(AVG(CASE WHEN Exited = 1 THEN Balance END), 0) AS avg_balance_churned,
    ROUND(AVG(CASE WHEN Exited = 0 THEN Balance END), 0) AS avg_balance_retained
FROM customers;

-- Q16. Revenue risk by country and churn contribution
SELECT
    Geography,
    ROUND(SUM(CASE WHEN Exited = 1 THEN Balance ELSE 0 END), 0) AS balance_of_churned,
    ROUND(SUM(CASE WHEN Exited = 1 THEN Balance ELSE 0 END) * 100.0 / SUM(Balance), 2) AS pct_of_country_balance_lost,
    ROUND(SUM(Exited) * 100.0 / (SELECT SUM(Exited) FROM customers), 2) AS pct_of_all_churn,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM customers), 2) AS pct_of_customers
FROM customers
GROUP BY Geography
ORDER BY pct_of_country_balance_lost DESC;