@echo off
echo ========================================================
echo      BANKING RESEARCH AUTOMATION PIPELINE
echo ========================================================
echo.
echo 1. Navigating to project directory...
cd /d "E:\programs\project\banking-research-automation"

echo 2. Running Python Data Engine (Fetching Live Data)...
python python/fetch_data.py

echo 3. Rendering the RMarkdown Report...
"C:\Program Files\R\R-4.5.2\bin\Rscript.exe" -e "rmarkdown::render('R/final_report.Rmd', output_dir='reports', output_file='Banking_Sector_Weekly_Update.html')"

echo.
echo ========================================================
echo SUCCESS: Report generated in the 'reports' folder.
echo You may close this window.
echo ========================================================
pause