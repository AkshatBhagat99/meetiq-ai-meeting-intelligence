-- MeetIQ analytical schema (portable SQL reference)
CREATE TABLE participants (
    participant_id VARCHAR(10) PRIMARY KEY,
    participant_name VARCHAR(100) NOT NULL,
    first_name VARCHAR(50),
    department VARCHAR(50),
    role VARCHAR(80),
    hourly_cost DECIMAL(10,2)
);

CREATE TABLE projects (
    project_id VARCHAR(10) PRIMARY KEY,
    project_name VARCHAR(100) NOT NULL,
    owning_department VARCHAR(50),
    strategic_priority VARCHAR(20),
    budget_usd DECIMAL(14,2)
);

CREATE TABLE meetings (
    meeting_id VARCHAR(10) PRIMARY KEY,
    meeting_title VARCHAR(200),
    meeting_date DATE,
    start_datetime TIMESTAMP,
    duration_minutes INTEGER,
    meeting_type VARCHAR(50),
    department VARCHAR(50),
    project_id VARCHAR(10),
    project_name VARCHAR(100),
    participant_count INTEGER,
    avg_hourly_cost DECIMAL(10,2),
    estimated_cost DECIMAL(12,2),
    agenda_topic_count INTEGER,
    agenda_topics TEXT,
    agenda_coverage DECIMAL(5,4),
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE transcript (
    transcript_id VARCHAR(12) PRIMARY KEY,
    meeting_id VARCHAR(10) NOT NULL,
    line_number DECIMAL(10,1),
    timestamp_seconds INTEGER,
    speaker_id VARCHAR(10),
    speaker_name VARCHAR(100),
    speaker_department VARCHAR(50),
    text TEXT,
    sentence_type VARCHAR(20),
    gold_owner_name VARCHAR(100),
    gold_due_date DATE,
    topic_name VARCHAR(100),
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id),
    FOREIGN KEY (speaker_id) REFERENCES participants(participant_id)
);

CREATE TABLE actions (
    action_id VARCHAR(12) PRIMARY KEY,
    meeting_id VARCHAR(10) NOT NULL,
    source_transcript_id VARCHAR(12),
    owner_id VARCHAR(10),
    owner_name VARCHAR(100),
    owner_department VARCHAR(50),
    action_description TEXT,
    topic_name VARCHAR(100),
    created_date DATE,
    due_date DATE,
    priority VARCHAR(20),
    status VARCHAR(30),
    completed_date DATE,
    days_overdue INTEGER,
    confidence_score DECIMAL(5,4),
    dependency_count INTEGER,
    reassignment_count INTEGER,
    owner_open_workload INTEGER,
    due_window_days INTEGER,
    overdue_probability DECIMAL(5,4),
    is_overdue INTEGER,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id),
    FOREIGN KEY (owner_id) REFERENCES participants(participant_id)
);

CREATE TABLE decisions (
    decision_id VARCHAR(12) PRIMARY KEY,
    meeting_id VARCHAR(10) NOT NULL,
    source_transcript_id VARCHAR(12),
    decision_text TEXT,
    decision_maker_id VARCHAR(10),
    decision_maker_name VARCHAR(100),
    decision_date DATE,
    project_id VARCHAR(10),
    status VARCHAR(30),
    produced_action_flag INTEGER,
    decision_turnaround_days INTEGER,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id)
);

CREATE TABLE risks (
    risk_id VARCHAR(12) PRIMARY KEY,
    meeting_id VARCHAR(10) NOT NULL,
    source_transcript_id VARCHAR(12),
    risk_description TEXT,
    probability INTEGER,
    impact INTEGER,
    risk_score INTEGER,
    severity VARCHAR(20),
    owner_id VARCHAR(10),
    owner_name VARCHAR(100),
    status VARCHAR(30),
    identified_date DATE,
    blocker_age_days INTEGER,
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id)
);

CREATE TABLE questions (
    question_id VARCHAR(12) PRIMARY KEY,
    meeting_id VARCHAR(10) NOT NULL,
    source_transcript_id VARCHAR(12),
    question_text TEXT,
    asked_by_id VARCHAR(10),
    asked_by_name VARCHAR(100),
    resolved_flag INTEGER,
    answer_text TEXT,
    resolution_days INTEGER,
    topic_name VARCHAR(100),
    FOREIGN KEY (meeting_id) REFERENCES meetings(meeting_id)
);
