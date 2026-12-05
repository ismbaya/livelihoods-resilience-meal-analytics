-- 02_indicator_views.sql
-- Logframe-style outcome indicators as views, so Power BI, Excel or any
-- client reads the same definitions.

DROP VIEW IF EXISTS v_indicators_overall;
CREATE VIEW v_indicators_overall AS
SELECT
    COUNT(*)                                                                  AS households_reached,
    SUM(CASE WHEN sex = 'Female' THEN 1 ELSE 0 END)                           AS female_respondents,
    ROUND(100.0 * SUM(CASE WHEN income_increased = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                              AS pct_income_increased,
    ROUND(AVG(income_before_ngn), 0)                                          AS avg_income_before_ngn,
    ROUND(AVG(income_after_ngn), 0)                                           AS avg_income_after_ngn,
    ROUND(100.0 * (AVG(income_after_ngn) - AVG(income_before_ngn)) / AVG(income_before_ngn), 1)
                                                                              AS pct_change_avg_income,
    ROUND(100.0 * SUM(CASE WHEN social_safety_net_enrolled = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                              AS pct_safety_net,
    SUM(CASE WHEN complaint_submitted = 'Yes' THEN 1 ELSE 0 END)              AS complaints_submitted,
    ROUND(100.0 * SUM(CASE WHEN complaint_resolved = 'Yes' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN complaint_submitted = 'Yes' THEN 1 ELSE 0 END), 0), 1)
                                                                              AS pct_complaints_resolved
FROM households;

DROP VIEW IF EXISTS v_lga_indicators;
CREATE VIEW v_lga_indicators AS
SELECT
    lga,
    COUNT(*)                                                                  AS households,
    ROUND(100.0 * SUM(CASE WHEN sex = 'Female' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_female,
    ROUND(AVG(income_before_ngn), 0)                                          AS avg_income_before_ngn,
    ROUND(AVG(income_after_ngn), 0)                                           AS avg_income_after_ngn,
    ROUND(AVG(income_change_ngn), 0)                                          AS avg_income_change_ngn,
    ROUND(100.0 * (AVG(income_after_ngn) - AVG(income_before_ngn)) / AVG(income_before_ngn), 1)
                                                                              AS pct_change_avg_income,
    ROUND(100.0 * SUM(CASE WHEN income_increased = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                              AS pct_income_increased,
    ROUND(100.0 * SUM(CASE WHEN social_safety_net_enrolled = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                              AS pct_safety_net,
    SUM(CASE WHEN complaint_submitted = 'Yes' THEN 1 ELSE 0 END)              AS complaints_submitted,
    ROUND(100.0 * SUM(CASE WHEN complaint_resolved = 'Yes' THEN 1 ELSE 0 END)
          / NULLIF(SUM(CASE WHEN complaint_submitted = 'Yes' THEN 1 ELSE 0 END), 0), 1)
                                                                              AS pct_complaints_resolved
FROM households
GROUP BY lga;

DROP VIEW IF EXISTS v_training_outcomes;
CREATE VIEW v_training_outcomes AS
SELECT
    training_received,
    COUNT(*)                                                                  AS households,
    ROUND(AVG(income_change_ngn), 0)                                          AS avg_income_change_ngn,
    ROUND(100.0 * (AVG(income_after_ngn) - AVG(income_before_ngn)) / AVG(income_before_ngn), 1)
                                                                              AS pct_change_avg_income,
    ROUND(100.0 * SUM(CASE WHEN income_increased = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                                              AS pct_income_increased
FROM households
GROUP BY training_received;
