-- enrich_postings.sql
-- Rule-based enrichment of staging.job_postings_deduped.
-- Seniority comes from the MINIMUM years of experience (0-1 Entry, 2-3 Mid, 4+ Senior).
-- Salary min/max/mid are parsed from text like "$58K-$116K".
-- salary_is_inferred is FALSE because no posting in this dataset is missing salary.
-- Output: enriched.job_postings_tagged

CREATE OR REPLACE TABLE `job-market-intelligence-504008.enriched.job_postings_tagged` AS
WITH parsed AS (
  SELECT
    *,
    SAFE_CAST(REGEXP_EXTRACT(experience_raw, r'^(\d+)') AS INT64) AS exp_min_years,
    SAFE_CAST(REGEXP_EXTRACT(experience_raw, r'to (\d+)') AS INT64) AS exp_max_years,
    SAFE_CAST(REGEXP_EXTRACT(salary_text_raw, r'\$(\d+)K') AS INT64) * 1000 AS salary_min_usd,
    SAFE_CAST(REGEXP_EXTRACT(salary_text_raw, r'-\$(\d+)K') AS INT64) * 1000 AS salary_max_usd
  FROM `job-market-intelligence-504008.staging.job_postings_deduped`
)
SELECT
  * EXCEPT (work_type_raw),
  work_type_raw AS employment_type,
  CASE
    WHEN exp_min_years <= 1 THEN 'Entry'
    WHEN exp_min_years <= 3 THEN 'Mid'
    WHEN exp_min_years >= 4 THEN 'Senior'
  END AS seniority,
  (salary_min_usd + salary_max_usd) / 2 AS salary_mid_usd,
  FALSE AS salary_is_inferred
FROM parsed;