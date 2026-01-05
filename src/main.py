import requests
import pandas as pd
from io import StringIO
import time
import os
from tqdm import tqdm  

# -----------------------------
# CONFIG
# -----------------------------
START_YEAR = 1950
END_YEAR = 2025
REPORTER = 862        # Venezuela
FLOW = "X"            # Exports
PARTNER = 0           # All partners
FREQ = "A"            # Annual
CLASSIFICATION = "HS" # Use HS codes for product categories
DATA_YEARLY_DIR = "../data/raw"

# Ensure data folder exists
os.makedirs(DATA_YEARLY_DIR, exist_ok=True)

BASE_URL = "https://comtrade.un.org/api/get"

# HS chapters (2-digit) for product categories (01–99)
HS_CHAPTERS = [str(i).zfill(2) for i in range(1, 100)]

# -----------------------------
# FUNCTION TO FETCH ANNUAL DATA FOR ONE YEAR AND HS CHAPTER
# -----------------------------
def fetch_year(year, cmd_code):
    params = {
        "reporterCode": REPORTER,
        "flowCode": FLOW,
        "partnerCode": PARTNER,
        "cmdCode": cmd_code,
        "freq": FREQ,
        "classification": CLASSIFICATION,
        "period": str(year),
        "format": "CSV"
    }
    response = requests.get(BASE_URL, params=params)
    if response.status_code != 200:
        print(f"Error {year} {cmd_code}: {response.status_code}")
        return None
    df = pd.read_csv(StringIO(response.text))
    return df

# -----------------------------
# MAIN LOOP
# -----------------------------
all_data = []


for year in tqdm(range(START_YEAR, END_YEAR + 1), desc="Years", unit="yr"):
    # Inner loop over HS chapters with progress bar
    for chapter in tqdm(HS_CHAPTERS, desc=f"HS chapters {year}", leave=False, unit="chap"):
        df = fetch_year(year, chapter)
        if df is not None and not df.empty:
            all_data.append(df)
        time.sleep(0.5)


# Concatenate all years
if all_data:
    final_df = pd.concat(all_data, ignore_index=True)

    # Keep only relevant columns
    final_df = final_df[["period", "cmdCode", "cmdDesc", "partnerCode", "partnerDesc", "tradeValue"]]

    # Save final CSV
    output_file = os.path.join(DATA_YEARLY_DIR, "venezuela_exports_yearly.csv")
    final_df.to_csv(output_file, index=False)
    print(f"Saved final CSV: {output_file}")
else:
    print("No data fetched.")
