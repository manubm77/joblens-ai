import pandas as pd

print("=== JOB POSTINGS ===")
df = pd.read_csv("job_postings.csv", on_bad_lines='skip', nrows=5)
print(df.columns.tolist())
print(df.head(2))

print("\n=== SALARIES ===")
ds = pd.read_csv("salaries.csv", on_bad_lines='skip', nrows=5)
print(ds.columns.tolist())
print(ds.head(2))