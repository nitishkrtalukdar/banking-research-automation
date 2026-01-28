# 🏦 Automated Banking Sector Research Pipeline

A fully automated "End-to-End" financial research pipeline that fetches live market data, processes financial ratios, and generates a professional HTML report with a single click.

**Tech Stack:** Python (Data Engine), R (Analysis & Reporting), Batch Scripting (Orchestration).

---

## 🚀 Key Features
* **Decoupled Architecture:** * **Python (`yfinance`, `pandas`)** acts as the ETL (Extract, Transform, Load) engine. It fetches live data for JPM, BAC, C, and WFC, handles missing data anomalies, and sanitizes the dataset.
    * **R (`tidyverse`, `rmarkdown`)** acts as the Presentation Layer. It consumes the clean CSV and renders a polished HTML report with `ggplot2` visualizations.
* **Crash-Proof Ingestion:** Implements smart-search logic to detect fiscal year mismatches (e.g., handling empty "2025" columns) and automatically revert to the latest valid filing.
* **One-Click Automation:** The entire pipeline is orchestrated via a Batch script (`generate_report.bat`), enabling headless execution.

## 🛠️ Architecture
1.  **Ingest:** Python queries Yahoo Finance API for Balance Sheet & Income Statement data.
2.  **Process:** Script calculates key ratios (ROE, Net Margin, Asset Turnover) and handles data gaps.
3.  **Store:** Cleaned data is saved to `data/processed/bank_financials_clean.csv`.
4.  **Report:** RMarkdown reads the processed data and renders `Banking_Sector_Weekly_Update.html`.

## 📊 Sample Output
*(You can add a screenshot of your report here later)*

## 💻 How to Run
**Prerequisites:**
* Python 3.x (`pip install yfinance pandas matplotlib seaborn`)
* R & RStudio (`install.packages(c("tidyverse", "rmarkdown", "knitr"))`)
* Pandoc

**Execution:**
Simply run the `generate_report.bat` file (Windows) or execute:
```bash
python python/fetch_data.py
Rscript -e "rmarkdown::render('R/final_report.Rmd')"