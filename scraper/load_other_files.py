import pandas as pd
from google.cloud import bigquery

PROJECT_ID = "job-market-intelligence-504008"

client = bigquery.Client(project=PROJECT_ID)
config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")


def load_table(df, table_name):
    table_id = f"{PROJECT_ID}.raw.{table_name}"
    job = client.load_table_from_dataframe(df, table_id, job_config=config)
    job.result()
    print(f"{table_name}: {len(df)} rows loaded")


# 1) Remote jobs (Excel, sirf asli data wali sheet)
remote = pd.read_excel(
    "data/remote_jobs_market_2026.xlsx",
    sheet_name="Remote Jobs Market 2026",
)
remote["posting_date"] = pd.to_datetime(remote["posting_date"]).dt.date
load_table(remote, "remote_jobs_market")

# 2) Salary benchmark (CSV, columns rename karke)
salary = pd.read_csv("data/salary_benchmark.csv")
salary = salary.rename(columns={
    "Job Title": "job_title",
    "Employment Type": "employment_type",
    "Experience Level": "experience_level",
    "Expertise Level": "expertise_level",
    "Salary": "salary",
    "Salary Currency": "salary_currency",
    "Company Location": "company_location",
    "Salary in USD": "salary_usd",
    "Employee Residence": "employee_residence",
    "Company Size": "company_size",
    "Year": "year",
})
load_table(salary, "salary_benchmark")