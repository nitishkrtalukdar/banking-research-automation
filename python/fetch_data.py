import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# 1. Setup
TICKERS = ['JPM', 'BAC', 'C', 'WFC']
DATA_PATH = "data/processed/bank_financials_clean.csv"
FIG_PATH_TREND = "figures/trend_comparison.png"
FIG_PATH_RISK = "figures/risk_efficiency.png"

os.makedirs("data/processed", exist_ok=True)
os.makedirs("figures", exist_ok=True)

print("--- STARTING PHASE 5: DEEP DIVE ANALYSIS (FIXED) ---")
all_data = []

# 2. Fetch Data Loop
for ticker in TICKERS:
    print(f"Fetching advanced data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        
        # Get financials and transpose
        fin = stock.financials.fillna(0).T
        bs = stock.balance_sheet.fillna(0).T
        
        merged = fin.join(bs, lsuffix='_fin', rsuffix='_bs')
        
        if 'Total Revenue' in merged.columns:
            merged = merged[merged['Total Revenue'] > 1000000]
        
        merged = merged.sort_index().tail(5)

        for date, row in merged.iterrows():
            year = date.year
            
            # --- EXTRACT CORE METRICS ---
            rev = row.get('Total Revenue', 0)
            net_income = row.get('Net Income', 0)
            pretax_income = row.get('Pretax Income', 0)
            
            # CRITICAL FIX: Calculate Expenses mathematically
            # If we can't find "Operating Expense", use (Revenue - Pretax Income)
            # This is a standard proxy for banks
            if pretax_income != 0:
                op_expense = rev - pretax_income
            else:
                op_expense = row.get('Operating Expense', row.get('Total Expenses', 0))
            
            equity = row.get('Stockholders Equity', row.get('Total Stockholder Equity', 0))
            liabilities = row.get('Total Liabilities Net Minority Interest', row.get('Total Liabilities', 0))
            shares = row.get('Basic Average Shares', 1) 

            # --- CALCULATE RATIOS ---
            roe = net_income / equity if equity > 0 else 0
            net_margin = net_income / rev if rev > 0 else 0
            eps = net_income / shares if shares > 0 else 0
            debt_to_equity = liabilities / equity if equity > 0 else 0
            
            # Efficiency Ratio (Should be around 0.50 - 0.70)
            # Formula: Non-Interest Expense / Revenue. We use our calculated proxy.
            efficiency_ratio = op_expense / rev if rev > 0 else 0
            
            bvps = equity / shares if shares > 0 else 0

            all_data.append({
                "Ticker": ticker,
                "Year": year,
                "Revenue": rev,
                "NetIncome": net_income,
                "ROE": roe,
                "NetMargin": net_margin,
                "EPS": eps,
                "DebtToEquity": debt_to_equity,
                "EfficiencyRatio": efficiency_ratio,
                "BVPS": bvps
            })
            
        print(f"✅ Success: {ticker}")

    except Exception as e:
        print(f"❌ Error processing {ticker}: {e}")

# 3. Save & Chart
if len(all_data) > 0:
    df = pd.DataFrame(all_data)
    df.sort_values(['Ticker', 'Year'], inplace=True)
    df['RevenueGrowth'] = df.groupby('Ticker')['Revenue'].pct_change()
    
    df.to_csv(DATA_PATH, index=False)
    print(f"Data saved to {DATA_PATH}")

    # Trend Chart
    print("Generating Trend Chart...")
    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=df, x="Year", y="ROE", hue="Ticker", marker="o", linewidth=2.5)
    plt.title("5-Year Profitability Trend (ROE)", fontsize=14)
    plt.savefig(FIG_PATH_TREND)
    
    # Risk Matrix Chart
    latest_year = df['Year'].max()
    latest_df = df[df['Year'] == latest_year]
    
    print("Generating Risk/Efficiency Chart...")
    plt.figure(figsize=(10, 6))
    sns.scatterplot(data=latest_df, x="EfficiencyRatio", y="DebtToEquity", hue="Ticker", s=300)
    
    # Add labels with a slight offset so they don't overlap the dots
    for i in range(latest_df.shape[0]):
        plt.text(
            latest_df.EfficiencyRatio.iloc[i]+0.005, 
            latest_df.DebtToEquity.iloc[i], 
            latest_df.Ticker.iloc[i],
            size='medium', color='black', weight='semibold'
        )

    plt.title(f"Risk vs. Efficiency Matrix ({latest_year})", fontsize=14)
    plt.xlabel("Efficiency Ratio (Lower is Better)")
    plt.ylabel("Debt-to-Equity (Leverage)")
    plt.grid(True)
    plt.savefig(FIG_PATH_RISK)
    print("All charts generated.")
else:
    print("❌ CRITICAL: No data fetched.")