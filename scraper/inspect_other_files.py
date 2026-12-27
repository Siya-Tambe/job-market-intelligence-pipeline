import pandas as pd

# File 1: Excel
x = pd.read_excel("data/remote_jobs_market_2026.xlsx", nrows=3)
print("===remote job market 2026.xlsx===")
print(x.columns.tolist())
print(x.iloc[0].to_dict())

# File 2: CSV
s = pd.read_csv("data/salary_benchmark.csv", nrows=3)
print("\n===salary_benchmark.csv===")
print(s.columns.tolist())
print(s.iloc[0].to_dict())