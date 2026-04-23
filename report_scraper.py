import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

STATE = "Jharkhand"
YEAR = "2024-2025"
URL = "https://nreganarep.nic.in/netnrega/MISreport4.aspx"

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

REPORTS = [
    "PFMS",
    "Financial Statement",
    "Labour-Material Ratio",
    "Agriculture Works",
    "Employment Generated",
    "GP-wise Employment",
    "Persondays",
    "Delay Compensation",
    "Works Completed",
    "Worker Details",
    "Women",
    "SC/ST",
    "Job Card Verification",
    "Social Audit",
    "Timely Payment",
    "Aadhaar",
    "FTO Status",
    "NMMS",
    "Amrit Sarovar",
    "Plantation",
    "Afforestation",
    "PMKSY"
]

def make_driver():
    """Create a Chrome driver with options to avoid bot detection."""
    opts = Options()
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-blink-features=AutomationControlled")
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    opts.add_experimental_option("useAutomationExtension", False)
    driver = webdriver.Chrome(options=opts)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def setup_page(driver):
    """Navigate and WAIT for user to solve Captcha AND select dropdowns."""
    driver.get(URL)
    print(f"   Page navigated.")
    print("\n" + "="*50)
    print(" 🛑 MANUAL SETUP REQUIRED IN BROWSER 🛑")
    print(" 1. Please solve the CAPTCHA in Chrome.")
    print(f" 2. Manually select Year: {YEAR}")
    print(f" 3. Manually select State: {STATE}")
    print(" 4. Wait until the giant list of 30+ reports appears on the screen.")
    print("="*50)

    # Wait indefinitely until the user presses Enter
    input("\n 👉 Press [ENTER] here in the terminal AFTER you have done all 4 steps...")
    print(" Resuming script... Extracting reports now!\n")


def find_and_click_report(driver, keyword):
    """Find and click a report link by keyword, FORCING it to open in a new tab."""
    links = driver.find_elements(By.TAG_NAME, "a")
    for link in links:
        try:
            text = link.text.strip()
            if keyword.lower() in text.lower():
                print(f"   Found link: '{text}' — opening in new tab...")
                # Force the link to open in a new tab
                driver.execute_script("arguments[0].setAttribute('target', '_blank');", link)
                driver.execute_script("arguments[0].click();", link)
                return True
        except Exception:
            continue
    return False


def get_report(report_name, driver):
    """Scrape a single report using the ALREADY AUTHENTICATED driver."""
    try:
        print(f"\n{'='*50}")
        print(f" Searching: {report_name}")
        
        # Save the original tab handle so we can return to it always
        dashboard_window = driver.current_window_handle
        
        found = find_and_click_report(driver, report_name)
        if not found:
            print(f"   ❌ Link not found for: {report_name}")
            return

        time.sleep(5) # Wait for new tab to load

        # Switch to the newly opened tab
        if len(driver.window_handles) > 1:
            driver.switch_to.window(driver.window_handles[-1])
            print(f"   Switched to new tab")

        print(f"   Extracting table from: {driver.current_url}")

        try:
            tables = pd.read_html(driver.page_source)
        except ValueError:
            print(f"   ❌ No HTML table found in page for: {report_name}")
            tables = []

        if tables:
            # Government websites use tables for layout. 
            # The actual data table is almost always the one with the most rows/columns.
            df = max(tables, key=len)
            
            df["state"] = STATE
            df["year"] = YEAR
            df["report"] = report_name

            filename = os.path.join(OUTPUT_DIR, report_name.replace(" ", "_") + ".csv")
            df.to_csv(filename, index=False)
            print(f"   ✅ Saved: {filename}  ({len(df)} rows)")
        else:
            print(f"   ❌ No table data for: {report_name}")

        # CLOSE NEW TAB AND RESTORE DASHBOARD
        if len(driver.window_handles) > 1:
            driver.close() # Close report tab
        driver.switch_to.window(dashboard_window) # Back to main dashboard

    except Exception as e:
        print(f"   ❌ Error in '{report_name}': {type(e).__name__}: {e}")
        # Failsafe cleanup
        if len(driver.window_handles) > 1:
            driver.close()
        driver.switch_to.window(dashboard_window)


# ── RUN ALL REPORTS ──────────────────────────────────────
if __name__ == "__main__":
    print(f"Starting scraper for STATE={STATE}, YEAR={YEAR}")
    print(f"CSVs will be saved to: {OUTPUT_DIR}\n")

    # ONE driver created exactly once!
    driver = make_driver()
    try:
        setup_page(driver) # Prompts for Captcha inside this function

        # Loop using the single loaded driver
        for report in REPORTS:
            get_report(report, driver)
            
    finally:
        driver.quit()

    saved = [f for f in os.listdir(OUTPUT_DIR) if f.endswith(".csv")]
    print(f"\n{'='*50}")
    print(f"Done! {len(saved)}/{len(REPORTS)} reports saved to:\n  {OUTPUT_DIR}")
