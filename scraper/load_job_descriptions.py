import time
import hashlib
from datetime import date, timedelta

import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "job-market-intelligence-504008"
TABLE_ID = f"{PROJECT_ID}.raw.job_postings"
CSV_PATH = "data/job_descriptions.csv"
N_BATCHES = 10
OVERLAP_FRACTION = 0.05

SCHEMA = [
    bigquery.SchemaField("posting_id", "STRING"),
    bigquery.SchemaField("source_platform", "STRING"),
    bigquery.SchemaField("job_title", "STRING"),
    bigquery.SchemaField("company", "STRING"),
    bigquery.SchemaField("location", "STRING"),
    bigquery.SchemaField("raw_description_text", "STRING"),
    bigquery.SchemaField("skills_text_raw", "STRING"),
    bigquery.SchemaField("experience_raw", "STRING"),
    bigquery.SchemaField("work_type_raw", "STRING"),
    bigquery.SchemaField("salary_text_raw", "STRING"),
    bigquery.SchemaField("posted_date", "DATE"),
    bigquery.SchemaField("date_scraped", "DATE"),
]


def make_posting_id(row):
    key = f"{row['Job Id']}|{row['Job Title']}|{row['Company']}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def transform(df):
    out = pd.DataFrame(index=df.index)
    out["posting_id"] = df.apply(make_posting_id, axis=1)
    out["source_platform"] = df["Job Portal"]
    out["job_title"] = df["Job Title"]
    out["company"] = df["Company"]
    out["location"] = df["location"].fillna("") + ", " + df["Country"].fillna("")
    out["raw_description_text"] = (
        df["Job Description"].fillna("") + " " + df["Responsibilities"].fillna("")
    )
    out["skills_text_raw"] = df["skills"]
    out["experience_raw"] = df["Experience"]
    out["work_type_raw"] = df["Work Type"]
    out["salary_text_raw"] = df["Salary Range"]
    out["posted_date"] = pd.to_datetime(df["Job Posting Date"]).dt.date
    return out


def build_batches(raw):
    shuffled = raw.sample(frac=1, random_state=42).reset_index(drop=True)
    chunks = [shuffled.iloc[i::N_BATCHES] for i in range(N_BATCHES)]

    today = date.today()
    batches, seen = [], []
    for i, chunk in enumerate(chunks):
        batch = chunk.copy()
        if seen:
            previous = pd.concat(seen)
            repeats = previous.sample(frac=OVERLAP_FRACTION, random_state=i)
            batch = pd.concat([batch, repeats])
        batch["date_scraped"] = today - timedelta(days=N_BATCHES - 1 - i)
        batches.append(batch)
        seen.append(chunk)
    return batches


def load(batches):
    client = bigquery.Client(project=PROJECT_ID)
    config = bigquery.LoadJobConfig(
        schema=SCHEMA,
        write_disposition="WRITE_APPEND",
    )
    for i, batch in enumerate(batches, start=1):
        job = client.load_table_from_dataframe(batch, TABLE_ID, job_config=config)
        job.result()
        print(f"Batch {i}/{len(batches)}: {len(batch)} rows loaded "
              f"(date_scraped = {batch['date_scraped'].iloc[0]})")
        time.sleep(15)

if __name__ == "__main__":
    df = pd.read_csv(CSV_PATH)
    raw = transform(df)
    print("Total source rows:", len(raw))
    load(build_batches(raw))