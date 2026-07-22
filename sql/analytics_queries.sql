-- 1. Executive scorecard
SELECT
    COUNT(DISTINCT m.meeting_id) AS total_meetings,
    ROUND(SUM(m.duration_minutes) / 60.0, 1) AS meeting_hours,
    ROUND(SUM(m.estimated_cost), 2) AS meeting_cost,
    ROUND(AVG(mm.effectiveness_score), 2) AS avg_effectiveness,
    SUM(mm.overdue_actions) AS overdue_actions,
    SUM(mm.unresolved_question_count) AS unresolved_questions
FROM meetings m
JOIN meeting_metrics mm ON m.meeting_id = mm.meeting_id;

-- 2. Overdue action rate by department
SELECT
    owner_department,
    COUNT(*) AS total_actions,
    SUM(is_overdue) AS overdue_actions,
    ROUND(100.0 * SUM(is_overdue) / COUNT(*), 2) AS overdue_rate_pct,
    ROUND(AVG(days_overdue), 2) AS avg_days_overdue
FROM actions
GROUP BY owner_department
ORDER BY overdue_rate_pct DESC;

-- 3. Action completion by owner using window functions
WITH owner_performance AS (
    SELECT
        owner_name,
        owner_department,
        COUNT(*) AS total_actions,
        SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END) AS completed_actions,
        SUM(is_overdue) AS overdue_actions
    FROM actions
    GROUP BY owner_name, owner_department
)
SELECT
    *,
    ROUND(100.0 * completed_actions / NULLIF(total_actions, 0), 2) AS completion_rate_pct,
    DENSE_RANK() OVER (PARTITION BY owner_department ORDER BY overdue_actions DESC) AS risk_rank_in_department
FROM owner_performance;

-- 4. Low-value meetings: costly and below-average effectiveness
SELECT
    m.meeting_id,
    m.meeting_title,
    m.meeting_date,
    m.meeting_type,
    m.participant_count,
    m.duration_minutes,
    m.estimated_cost,
    mm.effectiveness_score,
    mm.decision_count,
    mm.open_actions
FROM meetings m
JOIN meeting_metrics mm ON m.meeting_id = mm.meeting_id
WHERE m.estimated_cost > (SELECT AVG(estimated_cost) FROM meetings)
  AND mm.effectiveness_score < (SELECT AVG(effectiveness_score) FROM meeting_metrics)
ORDER BY m.estimated_cost DESC, mm.effectiveness_score ASC;

-- 5. Recurring unresolved topics
SELECT
    topic_name,
    COUNT(DISTINCT meeting_id) AS meetings_discussed,
    SUM(CASE WHEN resolution_status <> 'Resolved' THEN 1 ELSE 0 END) AS unresolved_mentions,
    ROUND(100.0 * SUM(CASE WHEN resolution_status <> 'Resolved' THEN 1 ELSE 0 END) / COUNT(*), 2) AS loop_rate_pct
FROM topics
GROUP BY topic_name
HAVING COUNT(DISTINCT meeting_id) >= 5
ORDER BY unresolved_mentions DESC;

-- 6. Decision-to-action conversion by project
SELECT
    m.project_name,
    COUNT(d.decision_id) AS decisions,
    SUM(d.produced_action_flag) AS decisions_with_actions,
    ROUND(100.0 * SUM(d.produced_action_flag) / NULLIF(COUNT(d.decision_id), 0), 2) AS conversion_rate_pct,
    ROUND(AVG(d.decision_turnaround_days), 2) AS avg_turnaround_days
FROM decisions d
JOIN meetings m ON d.meeting_id = m.meeting_id
GROUP BY m.project_name
ORDER BY conversion_rate_pct DESC;

-- 7. Risk heatmap source data
SELECT probability, impact, severity, status, COUNT(*) AS risk_count
FROM risks
GROUP BY probability, impact, severity, status
ORDER BY probability, impact;

-- 8. Monthly effectiveness and cost trend
SELECT
    SUBSTR(m.meeting_date, 1, 7) AS meeting_month,
    COUNT(*) AS meetings,
    ROUND(SUM(m.estimated_cost), 2) AS meeting_cost,
    ROUND(AVG(mm.effectiveness_score), 2) AS avg_effectiveness,
    SUM(mm.overdue_actions) AS overdue_actions
FROM meetings m
JOIN meeting_metrics mm ON m.meeting_id = mm.meeting_id
GROUP BY SUBSTR(m.meeting_date, 1, 7)
ORDER BY meeting_month;
