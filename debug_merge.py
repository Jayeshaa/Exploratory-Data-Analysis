import pandas as pd
from data import extract_table, clean_columns, remove_totals, add_prefix, urls, COMMON_KEYS

dfs = []
for name, url in urls.items():
    print(f"Processing: {name}...")
    df = extract_table(url)
    if df.empty: continue
    df = clean_columns(df)
    df = remove_totals(df)
    df["Financial_Year"] = "2024-2025"
    df = add_prefix(df, name)
    dfs.append((name, df))

print("\n--- Column Inspection ---")
for name, df in dfs:
    print(f"Report: {name}")
    print(f"Columns: {list(df.columns)}")
    print("-" * 20)
