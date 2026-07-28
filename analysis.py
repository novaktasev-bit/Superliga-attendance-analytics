import pandas as pd

# --- 1. LOAD DATA & STANDARDIZE COLUMNS ---
df = pd.read_csv("superliga_attendance.csv")

# Ensure all column names are lowercase to prevent KeyErrors
df.columns = df.columns.str.lower()

# Map potential column variations (handles clean_home/home_team)
rename_dict = {}
if "clean_home" in df.columns:
  rename_dict["clean_home"] = "home_team"
if "clean_away" in df.columns:
  rename_dict["clean_away"] = "away_team"

if rename_dict:
  df = df.rename(columns=rename_dict)


# --- 2. IMPUTATION (Fill NaNs with Team's Home Average) ---
# Calculate true home average attendance using only known values
known_home_avg = (
    df.dropna(subset=["attendance"])
    .groupby("home_team")["attendance"]
    .mean()
    .round(0)
)


# Function to fill missing attendance values
def fill_missing_attendance(row):
  if pd.isna(row["attendance"]):
    team = row["home_team"]
    return known_home_avg.get(team, 0.0)
  return row["attendance"]


# Apply imputation
df["attendance"] = df.apply(fill_missing_attendance, axis=1).astype(int)


# --- 3. HOME METRICS ---
home_stats = (
    df.groupby("home_team")["attendance"]
    .agg(
        home_matches="count",
        home_total="sum",
        home_avg="mean",
    )
    .reset_index()
    .rename(columns={"home_team": "Team"})
)


# --- 4. AWAY METRICS ---
away_stats = (
    df.groupby("away_team")["attendance"]
    .agg(
        away_matches="count",
        away_total="sum",
        away_avg="mean",
    )
    .reset_index()
    .rename(columns={"away_team": "Team"})
)


# --- 5. MERGE & CALCULATE OVERALL METRICS ---
stats = pd.merge(home_stats, away_stats, on="Team", how="outer").fillna(0)

stats["total_matches"] = stats["home_matches"] + stats["away_matches"]
stats["total_attendance"] = stats["home_total"] + stats["away_total"]
stats["overall_avg"] = stats["total_attendance"] / stats["total_matches"]

# Format averages to whole numbers
stats["home_avg"] = stats["home_avg"].round(0).astype(int)
stats["away_avg"] = stats["away_avg"].round(0).astype(int)
stats["overall_avg"] = stats["overall_avg"].round(0).astype(int)

# Sort by home average descending
stats = stats.sort_values(by="home_avg", ascending=False)


# --- 6. DISPLAY & EXPORT ---
print("=== SUPERLIGA ATTENDANCE ANALYSIS (WITH IMPUTATION) ===")
print(
    stats[
        [
            "Team",
            "home_matches",
            "home_avg",
            "away_avg",
            "total_matches",
            "overall_avg",
        ]
    ].to_string(index=False)
)

# Export as clean CSV
stats.to_csv("attendance_summary.csv", index=False, encoding="utf-8-sig")

# Export as formatted Excel with auto-fitted column widths
df_excel = stats.rename(
    columns={
        "Team": "TEAM",
        "home_matches": "HOME MATCHES",
        "home_total": "HOME TOTAL",
        "home_avg": "HOME AVG",
        "away_matches": "AWAY MATCHES",
        "away_total": "AWAY TOTAL",
        "away_avg": "AWAY AVG",
        "total_matches": "TOTAL MATCHES",
        "total_attendance": "TOTAL ATTENDANCE",
        "overall_avg": "OVERALL AVG",
    }
)

with pd.ExcelWriter("attendance_summary.xlsx", engine="openpyxl") as writer:
  df_excel.to_excel(writer, index=False, sheet_name="Summary")

  # Auto-adjust column widths based on maximum string length
  worksheet = writer.sheets["Summary"]
  for col in worksheet.columns:
    max_len = max(len(str(cell.value or "")) for cell in col)
    col_letter = col[0].column_letter
    worksheet.column_dimensions[col_letter].width = max(max_len + 3, 12)

print(
    "\nSuccess! Results exported to 'attendance_summary.csv' and"
    " 'attendance_summary.xlsx' with auto-adjusted columns."
)
