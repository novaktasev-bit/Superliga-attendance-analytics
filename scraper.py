import re
import pandas as pd
import requests
from bs4 import BeautifulSoup

# --- CONFIGURATION & INITIAL SETUP ---
BASE_URL = "https://fss.rs"
MAIN_PAGE_URL = (
    "https://fss.rs/takmicenje/mozzart-bet-super-liga-srbije-26-27/?script=lat"
)

# Fetch main tournament page
response = requests.get(MAIN_PAGE_URL)
soup = BeautifulSoup(response.text, "html.parser")

match_links = []


# --- HELPER FUNCTIONS ---
def clean_team_name(name):
  """Cleans team names by removing city names in parentheses and standalone brackets."""
  if pd.isna(name):
    return name

  # Remove city name in parentheses, e.g., " (Beograd)"
  clean = re.sub(r"\s*\(.*?\)", "", name)
  clean = re.sub(r"[()]", "", clean)
  return clean.strip()


def get_match_details(match_url):
  """Scrapes team names and attendance numbers from an individual match report page."""
  try:
    response = requests.get(match_url)
    if response.status_code != 200:
      return {"home_team": pd.NA, "away_team": pd.NA, "attendance": pd.NA}

    soup = BeautifulSoup(response.text, "html.parser")

    # Extract team names from <h1> header spans
    h1_tag = soup.find("h1", class_="fss-rez__title")

    if h1_tag:
      spans = h1_tag.find_all("span")
      raw_home = spans[0].get_text(strip=True) if len(spans) > 0 else pd.NA
      raw_away = spans[1].get_text(strip=True) if len(spans) > 1 else pd.NA

      # Clean team names
      home_team = clean_team_name(raw_home)
      away_team = clean_team_name(raw_away)
    else:
      home_team, away_team = pd.NA, pd.NA

    # Extract match attendance using Regular Expressions (Regex)
    page_text = soup.get_text()
    match = re.search(r"(?:Гледалаца|Gledalaca):\s*(\d+)", page_text)
    attendance = int(match.group(1)) if match else pd.NA

    return {
        "home_team": home_team,
        "away_team": away_team,
        "attendance": attendance,
    }

  except Exception as e:
    print(f"Error fetching {match_url}: {e}")
    return {"home_team": pd.NA, "away_team": pd.NA, "attendance": pd.NA}


# --- MAIN SCRAPING PIPELINE ---
# Collect all match report URLs from the main page
for a_tag in soup.find_all("a", href=True):
  href = a_tag["href"]
  if "izvestaj-sa-utakmice" in href:
    full_url = BASE_URL + href if href.startswith("/") else href
    if "?script=lat" not in full_url:
      full_url += "&script=lat" if "?" in full_url else "?script=lat"

    if full_url not in match_links:
      match_links.append(full_url)

# Iterate through collected links and gather match details
results = []
print(f"Starting scraping for {len(match_links)} match links...")

for link in match_links:
  match_data = get_match_details(link)
  results.append(match_data)

# --- DATA PROCESSING & EXPORT ---
df = pd.DataFrame(results)

# Save raw dataset as UTF-8 encoded CSV for analysis
df.to_csv("superliga_attendance.csv", index=False, encoding="utf-8-sig")

# Rename columns for presentation export
df_excel = df.rename(
    columns={
        "home_team": "HOME TEAM",
        "away_team": "AWAY TEAM",
        "attendance": "ATTENDANCE",
    }
)

# Export formatted Excel workbook with auto-fitted column widths
with pd.ExcelWriter("superliga_attendance.xlsx", engine="openpyxl") as writer:
  df_excel.to_excel(writer, index=False, sheet_name="Attendance")

  worksheet = writer.sheets["Attendance"]
  for col in worksheet.columns:
    max_len = max(len(str(cell.value or "")) for cell in col)
    col_letter = col[0].column_letter
    worksheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

print(
    "\nSuccess! Data exported to 'superliga_attendance.csv' and"
    " 'superliga_attendance.xlsx'."
)
