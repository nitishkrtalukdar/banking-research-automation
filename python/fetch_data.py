import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 1. Setup
TICKERS = ['JPM', 'BAC', 'C', 'WFC']
DATA_PATH = "data/processed/bank_financials_clean.csv"
FIG_PATH = "figures/peer_comparison.png"

# Ensure directories exist
os.makedirs("data/processed", exist_ok=True)
os.makedirs("figures", exist_ok=True)

print("--- STARTING PYTHON AUTOMATION ---")
data = []

# 2. Fetch Data Loop
for ticker in TICKERS:
    print(f"Fetching data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        
        # Get financials
        fin = stock.financials.fillna(0)
        bs = stock.balance_sheet.fillna(0)
        
        if fin.empty:
            print(f"⚠️  WARNING: No data for {ticker}. Skipping...")
            continue

        # --- SMART YEAR SELECTION ---
        # Find the most recent year where Total Revenue is NOT zero
        valid_date = None
        for date in fin.columns:
            # Check if this column has valid revenue
            if 'Total Revenue' in fin.index and fin.loc['Total Revenue', date] > 1000000: # Greater than 1M
                valid_date = date
                break
        
        if valid_date is None:
            print(f"❌ Error: Found data columns, but all Revenue values were 0 for {ticker}.")
            continue
            
        print(f"   -> Found valid data for year: {valid_date.year}")
        # -----------------------------

        # Extract Metrics using that valid date
        rev = fin.loc['Total Revenue', valid_date]
        net_income = fin.loc['Net Income', valid_date] if 'Net Income' in fin.index else 0
        
        # Try to find a matching date in Balance Sheet (or closest one)
        # We take the first column of BS because BS dates often align with Fin dates
        # but sometimes differ by a day. We assume closest alignment.
        bs_date = bs.columns[0] 
        
        assets = bs.loc['Total Assets', bs_date] if 'Total Assets' in bs.index else 0
        
        # Handle Equity naming
        equity = 0
        if 'Stockholders Equity' in bs.index:
            equity = bs.loc['Stockholders Equity', bs_date]
        elif 'Total Stockholder Equity' in bs.index:
            equity = bs.loc['Total Stockholder Equity', bs_date]
        elif 'Total Equity Gross Minority Interest' in bs.index:
            equity = bs.loc['Total Equity Gross Minority Interest', bs_date]

        # Calculate Ratios
        roe = net_income / equity if equity > 0 else 0
        net_margin = net_income / rev if rev > 0 else 0
        asset_turnover = rev / assets if assets > 0 else 0
        
        data.append({
            "Ticker": ticker,
            "Year": valid_date.year,
            "TotalRevenue": rev,
            "NetIncome": net_income,
            "TotalAssets": assets,
            "StockholdersEquity": equity,
            "ROE": roe,
            "NetMargin": net_margin,
            "AssetTurnover": asset_turnover
        })
        print(f"✅ Success: {ticker}")

    except Exception as e:
        print(f"❌ Error processing {ticker}: {e}")

# 3. Save CSV
if len(data) > 0:
    df = pd.DataFrame(data)
    df.to_csv(DATA_PATH, index=False)
    print(f"Data saved to {DATA_PATH}")

    # 4. Generate Chart
    print("Generating charts...")
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    sns.barplot(ax=axes[0], x="Ticker", y="ROE", data=df, hue="Ticker", palette="Reds", legend=False)
    axes[0].set_title("Return on Equity (ROE)")

    sns.barplot(ax=axes[1], x="Ticker", y="NetMargin", data=df, hue="Ticker", palette="Blues", legend=False)
    axes[1].set_title("Net Profit Margin")

    sns.barplot(ax=axes[2], x="Ticker", y="AssetTurnover", data=df, hue="Ticker", palette="Greens", legend=False)
    axes[2].set_title("Asset Turnover")

    plt.tight_layout()
    plt.savefig(FIG_PATH)
    print(f"Chart saved to {FIG_PATH}")
else:
    print("❌ CRITICAL: No valid data fetched.")

print("--- PYTHON AUTOMATION COMPLETE ---")