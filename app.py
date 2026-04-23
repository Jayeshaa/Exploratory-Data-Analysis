import pandas as pd
import requests
import io

# URL
url = "https://nreganarep.nic.in/netnrega/all_lvl_details_dashboard_new.aspx?fin_year=2024-2025&val=pd_outcome&Digest=qw%2f3O+eHAsVW%2fMwDme5KhA"

# Headers to mimic a browser
headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

try:
    print(f"📡 Fetching data from: {url}")
    response = requests.get(url, headers=headers)
    response.raise_for_status()

    # check if the response contains the "URL Tampered" message
    if "URL Tampered" in response.text:
        print("❌ Error: The website returned 'URL Tampered'. This site may require session cookies or specific navigation steps.")
    else:
        # Extract tables using io.StringIO to ensure it's treated as HTML content
        # The table has nested headers (2 rows)
        tables = pd.read_html(io.StringIO(response.text))
        
        if not tables:
            print("❌ No tables found on the page.")
        else:
            # Find the correct table (usually the largest one)
            df = max(tables, key=lambda x: x.shape[0])

            # Flatten multi-level columns if present
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = ['_'.join(str(i) for i in col).strip() for col in df.columns]
            else:
                df.columns = df.columns.astype(str).str.strip()

            # Remove total/header rows (usually contain "Total" or numbers from header)
            # We filter rows where the second column (District/State) contains "Total" or is empty
            df = df[~df.iloc[:, 1].astype(str).str.contains("Total", case=False, na=True)]
            
            # Remove rows that are just repetitions of header numbers (1, 2, 3...)
            # Often found in these government reports
            df = df[~df.iloc[:, 0].astype(str).str.match(r'^\d+$') | (df.iloc[:, 1].str.len() > 2)]

            # Save to CSV
            try:
                df.to_csv("b_mater_work.csv", index=False)
                print("✅ Data scraped and saved as b_mater_work.csv")
            except PermissionError:
                import time
                fallback_filename = f"b_mater_work{int(time.time())}.csv"
                df.to_csv(fallback_filename, index=False)
                print(f"⚠️ Permission denied for 'b_mater_work.csv' (is it open in Excel?). Saved as {fallback_filename} instead.")

            print("Shape:", df.shape)

except Exception as e:
    print(f"❌ An error occurred: {e}")