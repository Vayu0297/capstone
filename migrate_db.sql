-- Database Migration SQL Script
-- Run this script to add new columns for CTC calculator and AI matching features

-- Add columns to job table
ALTER TABLE job ADD COLUMN IF NOT EXISTS salary_min NUMERIC;
ALTER TABLE job ADD COLUMN IF NOT EXISTS salary_max NUMERIC;
ALTER TABLE job ADD COLUMN IF NOT EXISTS job_url VARCHAR(500);
ALTER TABLE job ADD COLUMN IF NOT EXISTS source VARCHAR(50) DEFAULT 'internal';
ALTER TABLE job ADD COLUMN IF NOT EXISTS indeed_job_key VARCHAR(200);

-- Add columns to user table
ALTER TABLE "user" ADD COLUMN IF NOT EXISTS expected_ctc NUMERIC;
ALTER TABLE "user" ADD COLUMN IF NOT EXISTS current_ctc NUMERIC;

-- Add columns to candidate table
ALTER TABLE candidate ADD COLUMN IF NOT EXISTS expected_ctc NUMERIC;
ALTER TABLE candidate ADD COLUMN IF NOT EXISTS current_ctc NUMERIC;

-- Update existing jobs to set source to 'internal' if NULL
UPDATE job SET source = 'internal' WHERE source IS NULL;

