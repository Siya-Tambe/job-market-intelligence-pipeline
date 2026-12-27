import pandas as pd
from pathlib import Path

path = Path("data/job_descriptions.csv")

print("Size(MB): ",round(path.stat().st_size / 104 / 1024, 1))

df = pd.read_csv(path, nrows=3) # Reading onlu 3 rows of the file (nrows=3)
print(df.columns.tolist())
print(df.iloc[0].to_dict())