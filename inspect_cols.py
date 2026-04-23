import pandas as pd
import requests
import io
from data import clean_columns, add_prefix, remove_totals, urls, COMMON_KEYS

def inspect():
    for name, url in urls.items():
        print(f"--- Investigating: {name} ---")
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Using StringIO to avoid FutureWarning
            tables = pd.read_html(io.StringIO(response.text))
            
            if not tables:
                print(f"Skipped {name}: No tables found")
                continue
                
            df = max(tables, key=lambda x: x.shape[0])
            print(f"Original columns: {list(df.columns)[:5]}... (Total: {len(df.columns)})")
            
            df = clean_columns(df)
            df = remove_totals(df)
            df["Financial_Year"] = "2024-2025"
            df = add_prefix(df, name)
            
            print(f"Processed columns: {list(df.columns)[:5]}... (Total: {len(df.columns)})")
            
            # Check for duplicates
            duplicates = [col for col in df.columns if list(df.columns).count(col) > 1]
            if duplicates:
                print(f"WARNING: Duplicate columns found in {name}: {set(duplicates)}")
            
            # Check if any column is named '0', '1', etc. after prefixing (shouldn't happen)
            digit_cols = [col for col in df.columns if str(col).isdigit()]
            if digit_cols:
                print(f"WARNING: Un-prefixed digit columns found: {digit_cols}")
                
        except Exception as e:
            print(f"Error inspecting {name}: {e}")
        print("\n")

if __name__ == "__main__":
    inspect()
