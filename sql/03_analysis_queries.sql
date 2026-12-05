-- 03_analysis_queries.sql
-- Named queries. python/02_run_sql.py saves each result to outputs/sql_results/.

-- name: overall_indicators
SELECT * FROM v_indicators_overall;

-- name: lga_indicators
SELECT * FROM v_lga_indicators ORDER BY pct_change_avg_income DESC;

-- name: training_outcomes
SELECT * FROM v_training_outcomes ORDER BY avg_income_change_ngn DESC;

-- name: outcomes_by_vulnerability_and_sex
SELECT vulnerability_group, sex,
       COUNT(*)                         AS households,
       ROUND(AVG(income_change_ngn), 0) AS avg_income_change_ngn,
       ROUND(100.0 * SUM(CASE WHEN income_increased = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_income_increased
FROM households
GROUP BY vulnerability_group, sex
ORDER BY vulnerability_group, sex;

-- name: safety_net_effect
-- Do households on a safety net report a different income change?
SELECT social_safety_net_enrolled,
       COUNT(*)                         AS households,
       ROUND(AVG(income_before_ngn), 0) AS avg_income_before_ngn,
       ROUND(AVG(income_change_ngn), 0) AS avg_income_change_ngn
FROM households
GROUP BY social_safety_net_enrolled;

-- name: complaints_by_lga
SELECT lga,
       SUM(CASE WHEN complaint_submitted = 'Yes' THEN 1 ELSE 0 END) AS submitted,
       SUM(CASE WHEN complaint_resolved  = 'Yes' THEN 1 ELSE 0 END) AS resolved,
       SUM(CASE WHEN complaint_submitted = 'Yes' AND complaint_resolved = 'No' THEN 1 ELSE 0 END) AS open_cases
FROM households
GROUP BY lga
ORDER BY open_cases DESC, lga;

-- name: households_with_income_drop
-- Follow-up list for the field team (IDs only, no names held in this data).
SELECT respondent_id, lga, community, training_received,
       income_before_ngn, income_after_ngn, income_change_ngn
FROM households
WHERE income_change_ngn < 0
ORDER BY income_change_ngn;

-- name: data_quality_flags
SELECT 'Household ID used twice' AS check_name, COUNT(*) AS records FROM households WHERE flag_household_id_duplicate = 'Yes'
UNION ALL
SELECT 'Male respondent in women-only group', COUNT(*) FROM households WHERE flag_sex_group_mismatch = 'Yes'
UNION ALL
SELECT 'Age missing or out of range', COUNT(*) FROM households WHERE age IS NULL
UNION ALL
SELECT 'Respondent ID suffixed (duplicate)', COUNT(*) FROM households WHERE respondent_id <> respondent_id_original;

-- name: lga_rank_by_income_gain
-- Window function: rank LGAs within the state by average income gain.
SELECT lga, avg_income_change_ngn,
       RANK() OVER (ORDER BY avg_income_change_ngn DESC) AS rank_income_gain
FROM v_lga_indicators;
