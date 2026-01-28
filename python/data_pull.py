import yfinance as yf
import pandas as pd
from pathlib import Path

# JPM CIB Focus: Major Money Center Banks
banks = {
    "JPMorgan Chase": "JPM",
    "Bank of America": "BAC",
    "Citigroup": "C",
    "Wells Fargo": "WFC"
}

financial_data = []

def get_value_for_date(df, date_col, candidates):
    """
    Defensively searching for a row label in the dataframe for a specific date column.
    """
    for label in candidates:
        if label in df.index:
            try:
                val = df.loc[label, date_col]
                # Handle cases where yfinance returns nan or unexpected types
                return float(val) if pd.notnull(val) else None
            except Exception:
                continue
    return None

print("Starting Data Ingestion...")

for bank, ticker in banks.items():
    print(f"Processing {bank} ({ticker})...")
    try:
        stock = yf.Ticker(ticker)
        
        # Get annual financials (multiple years)
        income_stmt = stock.financials
        balance_sheet = stock.balance_sheet
        
        if income_stmt.empty or balance_sheet.empty:
            print(f"!! No data found for {ticker}")
            continue

        # Common timestamps (Columns)
        # We iterate through income statement dates as the 'anchor'
        available_dates = income_stmt.columns
        
        for date in available_dates:
            # Income Statement Items
            revenue = get_value_for_date(income_stmt, date, ["Total Revenue", "Revenue", "TotalRevenue"])
            net_income = get_value_for_date(income_stmt, date, ["Net Income", "NetIncome", "Net Income (Loss)"])
            nii = get_value_for_date(income_stmt, date, ["Net Interest Income", "NetInterestIncome"])
            
            # Balance Sheet Items (Matching by column date)
            # Note: Sometimes BS and IS dates differ slightly; strict matching is safer for now
            if date in balance_sheet.columns:
                total_assets = get_value_for_date(balance_sheet, date, ["Total Assets", "Assets"])
                total_equity = get_value_for_date(balance_sheet, date, ["Total Stockholder Equity", "Stockholders Equity", "Total Equity"])
            else:
                total_assets = None
                total_equity = None

            if revenue and total_assets: # Basic validity check
                financial_data.append({
                    "Ticker": ticker,
                    "Company": bank,
                    "Date": date, # Keep datetime object for sorting
                    "Year": date.year,
                    "TotalRevenue": revenue,
                    "NetIncome": net_income,
                    "NetInterestIncome": nii,
                    "TotalAssets": total_assets,
                    "TotalEquity": total_equity
                })
                
    except Exception as e:
        print(f"Error processing {ticker}: {e}")

# Create DataFrame
df = pd.DataFrame(financial_data)

# Sort by Ticker and Date (Oldest to Newest for growth calcs)
df = df.sort_values(by=["Ticker", "Date"])

# Save
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

output_path = DATA_DIR / "bank_financials_timeseries.csv"
df.to_csv(output_path, index=False)

print(f"Success. Time-series data saved to {output_path}")
print(f"Total records: {len(df)}")