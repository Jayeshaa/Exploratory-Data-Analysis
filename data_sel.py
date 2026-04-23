from selenium import webdriver
import pandas as pd
import time

# Open browser
driver = webdriver.Chrome()

url = "https://nreganarep.nic.in/netnrega/all_lvl_details_dashboard_new.aspx?fin_year=2024-2025&val=pd_outcome&Digest=qw%2f3O+eHAsVW%2fMwDme5KhA"
driver.get(url)

time.sleep(5)  # wait for page load

# Check iframe (IMPORTANT)
iframes = driver.find_elements("tag name", "iframe")

if len(iframes) > 0:
    driver.switch_to.frame(iframes[0])

# Get page source
html = driver.page_source

# Extract tables
tables = pd.read_html(html)

print("Tables found:", len(tables))

# Choose largest table
df = max(tables, key=lambda x: x.shape[0])

# Clean
df.columns = df.columns.astype(str).str.strip()

# Remove totals
df = df[~df.astype(str).apply(lambda x: x.str.contains("Total", case=False)).any(axis=1)]

# Save
df.to_csv("master_work.csv", index=False)

print("✅ CSV created successfully!")

driver.quit()