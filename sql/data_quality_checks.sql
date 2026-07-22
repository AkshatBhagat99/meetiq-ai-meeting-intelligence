-- MeetIQ data-quality control queries

-- Duplicate primary keys: every query should return zero rows.
SELECT meeting_id, COUNT(*) FROM meetings GROUP BY meeting_id HAVING COUNT(*) > 1;
SELECT action_id, COUNT(*) FROM actions GROUP BY action_id HAVING COUNT(*) > 1;
SELECT transcript_id, COUNT(*) FROM transcript GROUP BY transcript_id HAVING COUNT(*) > 1;

-- Orphan records.
SELECT a.action_id FROM actions a LEFT JOIN meetings m ON a.meeting_id = m.meeting_id WHERE m.meeting_id IS NULL;
SELECT t.transcript_id FROM transcript t LEFT JOIN meetings m ON t.meeting_id = m.meeting_id WHERE m.meeting_id IS NULL;

-- Invalid date order.
SELECT action_id, created_date, due_date FROM actions WHERE due_date < created_date;
SELECT action_id, due_date, completed_date FROM actions WHERE completed_date IS NOT NULL AND completed_date < created_date;

-- Invalid categories.
SELECT DISTINCT status FROM actions WHERE status NOT IN ('Open', 'In Progress', 'Completed', 'Overdue', 'Escalated', 'Cancelled');
SELECT DISTINCT priority FROM actions WHERE priority NOT IN ('Critical', 'High', 'Medium', 'Low');

-- Invalid ranges.
SELECT * FROM actions WHERE confidence_score < 0 OR confidence_score > 1;
SELECT * FROM risks WHERE probability NOT BETWEEN 1 AND 5 OR impact NOT BETWEEN 1 AND 5;
SELECT * FROM meeting_metrics WHERE effectiveness_score NOT BETWEEN 0 AND 100;

-- Business control: completed actions should have a completion date.
SELECT action_id FROM actions WHERE status = 'Completed' AND completed_date IS NULL;

-- Business control: overdue status should align with is_overdue.
SELECT action_id, status, is_overdue FROM actions
WHERE (status IN ('Overdue', 'Escalated') AND is_overdue <> 1)
   OR (status NOT IN ('Overdue', 'Escalated') AND is_overdue <> 0);
