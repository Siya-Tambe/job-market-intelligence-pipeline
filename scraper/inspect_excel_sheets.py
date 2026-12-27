import pandas as pd

xl = pd.ExcelFile("data/remote_jobs_market_2026.xlsx")
print("Sheets: ",xl.sheet_names)

for name in xl.sheet_names:
    df = xl.parse(name, nrows=4)
    print(f"\n===Sheet: {name}===")
    print(df.columns.tolist())
    print(df.iloc[0].to_dict() if len(df) else "empty")
    
