import pandas as pd
import requests
from bs4 import BeautifulSoup
from functools import reduce
import io

COMMON_KEYS = ["State", "District", "Block", "GP", "Financial_Year"]

# -------------------------------
# EXTRACT TABLE
# -------------------------------
def extract_table(url):
    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()

        # Wrap in StringIO to avoid FutureWarning
        tables = pd.read_html(io.StringIO(response.text))

        if len(tables) == 0:
            raise ValueError("No tables found")

        df = max(tables, key=lambda x: x.shape[0])
        return df

    except Exception as e:
        print(f"Error extracting table from {url}: {e}")
        return pd.DataFrame()


# -------------------------------
# CLEAN COLUMNS
# -------------------------------
def clean_columns(df):
    if df.empty:
        return df

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [" ".join(col).strip() for col in df.columns]

    df.columns = df.columns.astype(str).str.strip()

    # Deduplicate columns (prevents MergeError with suffixes)
    new_columns = []
    seen = {}
    for col in df.columns:
        if col in seen:
            seen[col] += 1
            new_columns.append(f"{col}_{seen[col]}")
        else:
            seen[col] = 0
            new_columns.append(col)
    df.columns = new_columns

    rename_map = {
        "State Name": "State",
        "District Name": "District",
        "Dist Name": "District",
        "Block Name": "Block",
        "Panchayat": "GP",
        "Gram Panchayat": "GP"
    }

    df.rename(columns=rename_map, inplace=True)

    for col in ["State", "District", "Block", "GP"]:
        if col not in df.columns:
            df[col] = "ALL"

    for col in ["State", "District", "Block", "GP"]:
        df[col] = df[col].astype(str).str.strip()

    return df


# -------------------------------
# REMOVE TOTAL ROWS
# -------------------------------
def remove_totals(df):
    if df.empty:
        return df

    for col in ["State", "District", "Block", "GP"]:
        df = df[~df[col].str.contains("Total|Grand|All", case=False, na=False)]

    return df


# -------------------------------
# PREFIX
# -------------------------------
def add_prefix(df, prefix):
    if df.empty:
        return df

    # Force all columns to strings and prefix those not in COMMON_KEYS
    new_cols = []
    for col in df.columns:
        col_str = str(col).strip()
        if col_str in COMMON_KEYS:
            new_cols.append(col_str)
        else:
            new_cols.append(f"{prefix}_{col_str}")
    
    df.columns = new_cols
    return df


# -------------------------------
# YOUR REAL URLS
# -------------------------------
urls = {
    "account": "https://nreganarep.nic.in/netnrega/State_Html/Account_Verification_Staus_rpt.aspx?page=S&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=r/5bZphMPdPywwvUJL+J/g",

    "funds": "https://mnregaweb4.dord.gov.in/netnrega/writereaddata/citizen_out/fundstreportMtemp_Out34_2425_.html",

    "agency": "https://mnregaweb4.dord.gov.in/netnrega/state_html/executive_agency_report_new.aspx?page=s&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=t9++gNJxGl/u6nfcHnXIPw",

    "agri": "https://mnregaweb4.dord.gov.in/netnrega/agri_exp_n.aspx?page=S&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=r/5bZphMPdPywwvUJL+J/g",

    "employment": "https://nreganarep.nic.in/netnrega/demand_emp_demand.aspx?lflag=eng&file1=empprov&page1=s&state_name=JHARKHAND&state_code=34&fin=2024-2025&fin_year=2024-2025&source=national&Digest=fYGiAsJK9oOZoTguQ7hRzQ",

    "zero_emp": "https://nreganarep.nic.in/netnrega/state_html/monthwise_nil_pd.aspx?page=s&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=t9++gNJxGl/u6nfcHnXIPw",

    "delay": "https://mnregaweb4.dord.gov.in/netnrega/state_html/delay_comp.aspx?rb_mon=Y&page=S&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&rbl=0&Digest=4vzscbg4e0cQthR1dm9aJw",

    "works": "https://mnregaweb4.dord.gov.in/netnrega/work_target_achieve_report_well.aspx?page=s&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=t9++gNJxGl/u6nfcHnXIPw",

    "jobcard": "https://nreganarep.nic.in/netnrega/app_issue.aspx?page=s&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=t9++gNJxGl/u6nfcHnXIPw",

    "audit": "https://mnregaweb4.dord.gov.in/netnrega/SocialAuditFindings/SA-Calendar-AuditCompleted-Report.aspx?page=S&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&rep_type=SoA&Digest=08xqgDQEqLPID4rZ7RB+cQ",

    "payment": "https://mnregaweb4.dord.gov.in/netnrega/Paymentstatus.aspx?page=S&lflag=eng&rb_mode=&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=wRaw15NZK8jp+jpkOkqcKQ",

    "aadhaar": "https://nreganarep.nic.in/netnrega/UID/UidNPCIStatusRpt.aspx?DBT=&page=S&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&Digest=1tG5q0VGECbu4/IWoeQonw",

    "fto": "https://mnregaweb4.dord.gov.in/netnrega/FTO/FTOReport.aspx?page=s&mode=B&flg=W&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&dstyp=B&source=national&Digest=Mg8sRLAqn3JNoXiySvGwbw",

    "nmms": "https://mnregaweb4.dord.gov.in/netnrega/attendance_status.aspx?page=S&short_name=JH&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=jTiMyzWYBGKuZFgeV74Lvg",

    "plantation": "https://mnregaweb4.nic.in/nregaarch/JSA_ctr_nurseries_plantation_dtl.aspx?page=s&lflag=eng&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=t9++gNJxGl/u6nfcHnXIPw",

    "pmksy": "https://mnregaweb4.dord.gov.in/netnrega/PMKSY_report.aspx?fin_year=2024-2025&source=national&Digest=A5biDOmxWUswueiINVvFwg",

    "amrit": "https://mnregaweb4.dord.gov.in/netnrega/amrit_sarovar_rpt.aspx?page=S&short_name=JH&state_name=JHARKHAND&state_code=34&fin_year=2024-2025&source=national&Digest=jTiMyzWYBGKuZFgeV74Lvg"
}

# -------------------------------
# MAIN EXECUTION
# -------------------------------
if __name__ == "__main__":
    dfs = []

    for name, url in urls.items():
        print(f"Processing: {name}")

        df = extract_table(url)

        if df.empty:
            print(f"Skipped {name}")
            continue

        df = clean_columns(df)
        df = remove_totals(df)

        df["Financial_Year"] = "2024-2025"
        df = add_prefix(df, name)

        dfs.append(df)

    # -------------------------------
    # MERGE
    # -------------------------------
    if dfs:
        print("\nMerging dataframes...")
        final_df = reduce(
            lambda left, right: pd.merge(left, right, on=COMMON_KEYS, how="outer"),
            dfs
        )

        final_df = final_df.groupby(COMMON_KEYS).first().reset_index()

        final_df.to_csv("mgnrega_master_dataset.csv", index=False)

        print("✅ Done! File saved.")
        print("Shape:", final_df.shape)

    else:
        print("❌ No data extracted")