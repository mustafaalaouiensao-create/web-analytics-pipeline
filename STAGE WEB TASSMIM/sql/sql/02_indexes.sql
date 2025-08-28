-- 02_indexes.sql
USE analytics;

CREATE INDEX idx_raw_ts ON raw_events (timestamp);
CREATE INDEX idx_clean_ts ON events_cleaned (timestamp);
CREATE INDEX idx_clean_session ON events_cleaned (session_id);
CREATE INDEX idx_clean_ip ON events_cleaned (ip);
