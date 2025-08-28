-- 01_schema.sql
CREATE DATABASE IF NOT EXISTS analytics CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE analytics;

-- Table brute (staging)
CREATE TABLE IF NOT EXISTS raw_events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME NOT NULL,
    ip VARCHAR(45),
    url TEXT,
    referrer TEXT,
    user_agent TEXT,
    navigateur VARCHAR(50),
    os VARCHAR(50),
    status_code INT,
    response_time FLOAT,
    event_type VARCHAR(50)
);

-- Table enrichie (après nettoyage)
CREATE TABLE IF NOT EXISTS events_cleaned (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME NOT NULL,
    ip VARCHAR(45),
    session_id VARCHAR(120),
    pays VARCHAR(50),
    ville VARCHAR(50),
    device VARCHAR(50),
    url TEXT,
    referrer TEXT,
    navigateur VARCHAR(50),
    os VARCHAR(50),
    status_code INT,
    response_time FLOAT,
    event_type VARCHAR(50)
);

-- Vue analytique : visites par jour
CREATE OR REPLACE VIEW kpi_visites_par_jour AS
SELECT DATE(timestamp) AS jour, COUNT(*) AS nb_visites
FROM events_cleaned
GROUP BY DATE(timestamp);

-- Vue codes HTTP
CREATE OR REPLACE VIEW kpi_status_code AS
SELECT status_code, COUNT(*) AS nb
FROM events_cleaned
GROUP BY status_code;

-- Vue Funnel (à adapter selon URLs de ton site)
CREATE OR REPLACE VIEW funnel_simple AS
SELECT session_id,
       SUM(CASE WHEN url LIKE '%produit%' THEN 1 ELSE 0 END) AS vues_produit,
       SUM(CASE WHEN url LIKE '%panier%'  THEN 1 ELSE 0 END) AS vues_panier,
       SUM(CASE WHEN url LIKE '%paiement%' THEN 1 ELSE 0 END) AS vues_paiement,
       SUM(CASE WHEN url LIKE '%confirmation%' THEN 1 ELSE 0 END) AS vues_confirmation
FROM events_cleaned
GROUP BY session_id;
