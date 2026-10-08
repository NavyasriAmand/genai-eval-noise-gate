CREATE VIEW IF NOT EXISTS v_slice_flips AS
SELECT
    slice_name,
    COUNT(*) AS sample_count,
    SUM(CASE WHEN baseline_pass = 1 AND candidate_pass = 0 THEN 1 ELSE 0 END) AS regressions,
    SUM(CASE WHEN baseline_pass = 0 AND candidate_pass = 1 THEN 1 ELSE 0 END) AS improvements,
    ROUND(AVG(candidate_pass - baseline_pass) * 100.0, 2) AS net_delta_pct
FROM eval_items
GROUP BY slice_name;

CREATE VIEW IF NOT EXISTS v_judge_bias AS
SELECT
    slice_name,
    COUNT(*) AS total_items,
    SUM(CASE WHEN judge_pass != human_pass THEN 1 ELSE 0 END) AS disagreements,
    ROUND(AVG(judge_pass - human_pass) * 100.0, 2) AS judge_inflation_pct
FROM eval_items
GROUP BY slice_name;

CREATE VIEW IF NOT EXISTS v_gate_findings AS
SELECT code, slice_name, detail, severity
FROM eval_findings;
