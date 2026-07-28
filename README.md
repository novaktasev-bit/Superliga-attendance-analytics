# ⚽ Serbian SuperLiga Attendance Analytics

An end-to-end Python data pipeline that scrapes match reports from the official Football Association of Serbia (FSS) website, cleans the data, handles missing attendance values through imputation, and exports structured statistical summaries.

---

## 🛠️ Tech Stack & Skills

* **Python 3**
* **Web Scraping:** `requests`, `BeautifulSoup4`
* **Data Manipulation & Imputation:** `pandas`
* **Data Cleaning:** `re` (Regular Expressions)
* **Excel Automation:** `openpyxl`

---

## 🚀 Pipeline Overview

1. **Scraping (`scraper.py`):**
   * Collects match report links for the season.
   * Extracts team names and match attendance.
   * Cleans team names using Regex (removes city names in parentheses and stray symbols).
   * Exports raw data to `superliga_attendance.csv` and auto-formatted `superliga_attendance.xlsx`.

2. **Analysis (`analysis.py`):**
   * Loads the scraped match data.
   * **Data Imputation:** Fills missing attendance figures (`NaN`) using each team's true home average.
   * Aggregates total/average attendance for Home, Away, and Overall matches.
   * Exports summary reports to `attendance_summary.csv` and `attendance_summary.xlsx` with auto-adjusted column widths.

---

## 📁 Repository Structure

```text
.
├── scraper.py               # Web scraping & raw data export script
├── analysis.py              # Data cleaning, imputation & analytics script
├── superliga_attendance.csv # Scraped raw match dataset
├── attendance_summary.csv   # Aggregated team attendance summary (CSV)
└── attendance_summary.xlsx  # Formatted Excel report
