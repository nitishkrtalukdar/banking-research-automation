# 01_clean_and_calc.R
# Purpose: Clean raw financial data and calculate DuPont metrics
# Author: [Your Name]

library(tidyverse) # The "Swiss Army Knife" of R data science

# 1. Load Data
# R handles paths differently. "../" goes up one level.
raw_data <- read_csv("data/raw/bank_financials_timeseries.csv")

# 2. Data Cleaning & Transformation
# We use the pipe operator '%>%' (read it as "and then")
clean_data <- raw_data %>%
  
  # Ensure the Date column is recognized as a date object
  mutate(Date = as.Date(Date)) %>%
  
  # Sort by Company and Year to ensure growth calcs are accurate
  arrange(Ticker, Date) %>%
  
  # 3. Calculate Core Ratios (The DuPont Framework)
  mutate(
    # Profitability: Net Income / Revenue
    Net_Margin = NetIncome / TotalRevenue,
    
    # Efficiency: Revenue / Total Assets
    Asset_Turnover = TotalRevenue / TotalAssets,
    
    # Leverage: Total Assets / Total Equity (Risk metric)
    Fin_Leverage = TotalAssets / TotalEquity,
    
    # Return on Equity: The "North Star" metric for banks
    ROE = NetIncome / TotalEquity
  ) %>%
  
  # 4. Clean up infinite values or NaNs (Defensive Coding)
  filter(is.finite(ROE)) %>%
  
  # 5. Formatting for readability (Optional, but good for inspection)
  mutate(
    ROE_Pct = scales::percent(ROE, accuracy = 0.1),
    Net_Margin_Pct = scales::percent(Net_Margin, accuracy = 0.1)
  )

# 6. Quality Check (The "Sanity Check")
# Does the DuPont identity hold? (Margin * Turnover * Leverage should approx equal ROE)
clean_data <- clean_data %>%
  mutate(DuPont_Check = Net_Margin * Asset_Turnover * Fin_Leverage,
         Diff = abs(ROE - DuPont_Check))

# Print a summary to console to verify
print("Data Preview:")
print(head(clean_data %>% select(Ticker, Date, ROE, Net_Margin, Fin_Leverage)))

# 7. Save Processed Data
write_csv(clean_data, "data/processed/bank_financials_clean.csv")
print("Success: Cleaned data saved to data/processed/")