# job-market-intelligence-pipeline
End-to-end data pipeline for job market trend analysis - BigQuery, dbt, Power BI, and an AI query layer

## Project Status (updated Dec 2026)

| Phase | Status |
|---|---|
| Phase 0: Setup (GCP, BigQuery, repo, venv) | Done |
| Phase 1: Data foundation (raw + staging layers) | Done |
| Phase 2: NLP enrichment (seniority, salary, skills) | Done |
| Phase 3: dbt models | Next |
| Phase 4: Power BI dashboard | Planned |
| Phase 5: AI query layer (Gemini) | Planned |

## Architecture (so far)

Kaggle datasets (CSV/XLSX) -> Python loaders -> BigQuery `raw` -> SQL dedupe -> `staging` -> SQL enrichment -> `enriched` -> (dbt -> Power BI / AI layer)

| Layer | Table | Rows | Notes |
|---|---|---|---|
| raw | `job_postings` | 1225 | Append-only, loaded in 10 simulated daily batches with ~5% overlapping duplicates |
| raw | `remote_jobs_market` | 500 | Remote jobs dataset (salary, skills, days to hire, applicants) |
| raw | `salary_benchmark` | 5736 | Salary reference data |
| staging | `job_postings_deduped` | 1000 | Latest `date_scraped` kept per `posting_id` (SHA-256 hash) |
| enriched | `job_postings_tagged` | 1000 | Seniority, salary min/max/mid, employment type |
| enriched | `job_skills` | 2833 | One row per (posting, skill); 955 of 1000 postings covered |

## Key Decisions

- **Static datasets instead of live scraping.** Loaded in simulated batches to demonstrate incremental loading and deduplication without scraper maintenance risk.
- **LinkedIn, Glassdoor and Handshake excluded** because of ToS and anti-bot restrictions.
- **Rule-based NLP instead of ML.** Seniority comes from minimum years of experience (0-1 Entry, 2-3 Mid, 4+ Senior); skills come from a regex dictionary. Simple, explainable and easy to debug.
- **BigQuery Sandbox.** dbt models will use `table` materialization because the Sandbox does not support DML/MERGE (needed for incremental models). Incremental logic is demonstrated in the Python loader instead.

## Data Notes and Limitations

- The job postings dataset looks synthetic: fields are not correlated (for example, an "Intern" posting can ask for 5+ years of experience). Insights are for demonstration, not real market conclusions.
- No posting had a missing salary, so salary inference was not needed (`salary_is_inferred` is always FALSE).
- Descriptions contain no remote/hybrid keywords, so remote analysis uses the separate `remote_jobs_market` dataset.
- Skill tagging is dictionary-based (about 95% coverage). Skills outside the dictionary are missed.
- Enrichment was validated by manually spot-checking 2 rounds of 25 postings.

## How to Run (Phases 1-2)

1. Create and activate a virtual environment, then `pip install -r requirements.txt`
2. Point `GOOGLE_APPLICATION_CREDENTIALS` to your service account key (keep the key outside the repo)
3. Create datasets `raw`, `staging`, `enriched` in BigQuery (location `asia-south1`)
4. Load data:
   - `python scraper/load_job_descriptions.py`
   - `python scraper/load_other_files.py`
5. Run the SQL in BigQuery to build the layers, in this order:
   1. staging dedupe (`ROW_NUMBER()` over `posting_id`, latest `date_scraped`)
   2. `nlp/enrich_postings.sql`
   3. `nlp/enrich_skills.sql`

> BigQuery Sandbox tables expire after 60 days. To rebuild everything, re-run steps 4 and 5.