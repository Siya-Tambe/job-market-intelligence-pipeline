-- staging_dedupe.sql
-- Keep only the latest scraped row per posting_id.
CREATE OR REPLACE TABLE `job-market-intelligence-504008.staging.job_postings_deduped` AS
SELECT * EXCEPT (rn)
FROM (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY posting_id
      ORDER BY date_scraped DESC
    ) AS rn
  FROM `job-market-intelligence-504008.raw.job_postings`
)
WHERE rn = 1;