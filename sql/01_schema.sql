-- 01_schema.sql
-- One row per surveyed household respondent (clean file from python/01_clean.py).
-- Runs on SQLite and PostgreSQL. In PostgreSQL use NUMERIC for the income fields.

DROP TABLE IF EXISTS households;

CREATE TABLE households (
    respondent_id               VARCHAR(12) PRIMARY KEY,
    respondent_id_original      VARCHAR(12) NOT NULL,
    household_id                VARCHAR(10) NOT NULL,
    state                       VARCHAR(30) NOT NULL,
    lga                         VARCHAR(40) NOT NULL,
    ward                        VARCHAR(30),
    community                   VARCHAR(40),
    sex                         VARCHAR(10) CHECK (sex IN ('Male', 'Female')),
    age                         INTEGER CHECK (age BETWEEN 18 AND 100),
    age_group                   VARCHAR(10),
    vulnerability_group         VARCHAR(40),
    disability_status           VARCHAR(3)  CHECK (disability_status IN ('Yes', 'No')),
    training_received           VARCHAR(40),
    social_safety_net_enrolled  VARCHAR(3)  CHECK (social_safety_net_enrolled IN ('Yes', 'No')),
    income_before_ngn           INTEGER NOT NULL,
    income_after_ngn            INTEGER NOT NULL,
    income_change_ngn           INTEGER,
    income_change_pct           REAL,
    income_increased            VARCHAR(3),
    complaint_submitted         VARCHAR(3),
    complaint_resolved          VARCHAR(15),
    flag_household_id_duplicate VARCHAR(3),
    flag_sex_group_mismatch     VARCHAR(3)
);

CREATE INDEX idx_households_lga ON households (lga);
CREATE INDEX idx_households_training ON households (training_received);
