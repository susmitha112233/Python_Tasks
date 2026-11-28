# =====================================================================
#                 RAILWAY TRACK DATA ANALYSIS
# =====================================================================


# IMPORTING REQUIRED LIBRARIES
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# SETTINGS
CSV_FILE = "railway_gauges.csv"
GRAPH_FOLDER = "graphs"

GAUGES = ["Broad Gauge", "Metre Gauge", "Narrow Gauge"]

os.makedirs(GRAPH_FOLDER, exist_ok=True)


# =====================================================================
# SCENARIO 1: Loading and Cleaning Railway Data
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 1: Loading and Cleaning Railway Data")
print("=" * 60)

# Load the railway dataset
df = pd.read_csv(CSV_FILE)

# Display first 5 rows
print("\nFirst 5 rows:")
print(df.head())

# Display column names
print("\nColumn names:")
print(list(df.columns))

# Check missing values
print("\nMissing values before cleaning:")
print(df.isnull().sum())

# Replace missing values with 0
df = df.fillna(0)

# Convert track columns into numeric values
numeric_columns = GAUGES + ["Total"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# Display missing values after cleaning
print("\nMissing values after cleaning:")
print(df.isnull().sum())

# Display data types
print("\nData types:")
print(df.dtypes)

# Extract starting year
df["Start_Year"] = df["Year"].astype(str).str[:4].astype(int)


# =====================================================================
# SCENARIO 2: Total Railway Track Growth
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 2: Total Railway Track Growth")
print("=" * 60)

# Select Year and Total columns
year_total = df[["Year", "Total"]]

print("\nYear and Total Track Data:")
print(year_total.head())

# Draw line graph
plt.figure(figsize=(10, 5))

plt.plot(year_total["Year"], year_total["Total"],
         marker="o", color="darkblue")

# Add graph title and labels
plt.title("Total Railway Tracks Over the Years")
plt.xlabel("Year")
plt.ylabel("Total Tracks")

# Display years properly
plt.xticks(range(0, len(df), 4),
           df["Year"][::4], rotation=45)

plt.grid(True)
plt.tight_layout()

# Save graph
plt.savefig(os.path.join(GRAPH_FOLDER, "total_tracks_line.png"))

plt.show()
plt.close()

# Compare first year and last year
first_total = df["Total"].iloc[0]
last_total = df["Total"].iloc[-1]

change = last_total - first_total

print("\nFirst year total:", first_total)
print("Last year total:", last_total)
print("Overall change:", change)

# Calculate trend
x_numbers = np.arange(len(df))

slope = np.polyfit(x_numbers, df["Total"], 1)[0]

print("Trend line slope:", round(slope, 2))

# Identify trend
if change > 0:
    print("Trend: Increasing overall.")
else:
    print("Trend: Decreasing overall.")

if abs(slope) < 1:
    print("Note: Growth is small and uneven.")


# =====================================================================
# SCENARIO 3: Comparing Tracks After 2000
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 3: Comparing Tracks After 2000")
print("=" * 60)

# Filter years after 2000
recent = df[df["Start_Year"] > 2000]

# Select required columns
recent = recent[["Year"] + GAUGES]

print("\nRailway data after 2000:")
print(recent)

# Create positions for bars
x_positions = np.arange(len(recent))

bar_width = 0.25

# Draw grouped bar chart
plt.figure(figsize=(12, 6))

plt.bar(x_positions - bar_width,
        recent["Broad Gauge"],
        bar_width,
        label="Broad Gauge")

plt.bar(x_positions,
        recent["Metre Gauge"],
        bar_width,
        label="Metre Gauge")

plt.bar(x_positions + bar_width,
        recent["Narrow Gauge"],
        bar_width,
        label="Narrow Gauge")

# Add title and labels
plt.title("Railway Tracks After 2000")
plt.xlabel("Year")
plt.ylabel("Track Length")

plt.xticks(x_positions, recent["Year"], rotation=45)

plt.legend()
plt.tight_layout()

# Save graph
plt.savefig(os.path.join(GRAPH_FOLDER, "tracks_after_2000_bar.png"))

plt.show()
plt.close()

# Compare track totals
recent_totals = recent[GAUGES].sum()

print("\nTrack totals after 2000:")
print(recent_totals)

# Find the dominant track type
print("\nDominant track type in recent years:",
      recent_totals.idxmax())


# =====================================================================
# SCENARIO 4: Track Length Percentage
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 4: Track Length Percentage")
print("=" * 60)

# Calculate total of each track type
track_totals = df[GAUGES].sum()

print("\nTotal of each track type:")
print(track_totals)

# Draw pie chart
plt.figure(figsize=(7, 7))

plt.pie(track_totals,
         labels=track_totals.index,
         autopct="%1.1f%%",
         startangle=90)

plt.title("Percentage of Each Track Type")

# Save graph
plt.savefig(os.path.join(GRAPH_FOLDER, "track_percentage_pie.png"))

plt.show()
plt.close()

# Find the track type with the highest contribution
top_track = track_totals.idxmax()

top_percent = track_totals.max() / track_totals.sum() * 100

print("\nHighest contributing track type:", top_track)

print(f"{top_track} contributes the most "
      f"({top_percent:.1f}%).")


# =====================================================================
# SCENARIO 5: Complete Railway Track Analysis
# =====================================================================

print("\n" + "=" * 60)
print("SCENARIO 5: Complete Railway Track Analysis")
print("=" * 60)

# Calculate percentage of each track type
df["% Broad Gauge"] = df["Broad Gauge"] / df["Total"] * 100
df["% Metre Gauge"] = df["Metre Gauge"] / df["Total"] * 100
df["% Narrow Gauge"] = df["Narrow Gauge"] / df["Total"] * 100

print("\nTrack percentages:")
print(df[["Year", "% Broad Gauge",
           "% Metre Gauge", "% Narrow Gauge"]].round(1).head())

# Calculate yearly growth
growth = np.diff(df["Total"].values)

growth_years = df["Year"].values[1:]

# Find top 3 highest growth years
top3_index = np.argsort(growth)[-3:]

print("\nYears with highest growth:")

for i in top3_index[::-1]:
    print(f"{growth_years[i]} -> +{growth[i]}")


# ---------------------------------------------------------------------
# GRAPH 1: Railway Track Trend
# ---------------------------------------------------------------------

plt.figure(figsize=(11, 6))

# Plot all track types
for gauge in GAUGES + ["Total"]:
    plt.plot(df["Year"], df[gauge], label=gauge)

# Highlight highest growth years
for i in top3_index:
    plt.axvspan(i + 0.5, i + 1.5,
                color="red", alpha=0.25)

plt.plot([], [], color="red",
         alpha=0.25, linewidth=8,
         label="Highest growth years")

plt.title("Railway Track Trend")
plt.xlabel("Year")
plt.ylabel("Track Length")

plt.xticks(range(0, len(df), 4),
           df["Year"][::4], rotation=45)

plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "all_tracks_line.png"))

plt.show()
plt.close()


# ---------------------------------------------------------------------
# GRAPH 2: Track Length Percentage Comparison
# ---------------------------------------------------------------------

plt.figure(figsize=(11, 6))

# Starting position of stacked bars
bottom_values = np.zeros(len(df))

percentage_columns = [
    "% Broad Gauge",
    "% Metre Gauge",
    "% Narrow Gauge"
]

for col, color in zip(
        percentage_columns,
        ["tab:blue", "tab:orange", "tab:green"]):

    plt.bar(df["Year"],
            df[col],
            bottom=bottom_values,
            label=col,
            color=color)

    bottom_values = bottom_values + df[col].values

plt.title("Track Length Percentage Comparison")
plt.xlabel("Year")
plt.ylabel("Percentage of Total (%)")

plt.xticks(range(0, len(df), 4),
           df["Year"][::4], rotation=45)

plt.ylim(0, 118)

plt.legend(loc="upper center", ncol=3)
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "track_percentage_stacked.png"))

plt.show()
plt.close()


# ---------------------------------------------------------------------
# GRAPH 3: Yearly Railway Track Growth
# ---------------------------------------------------------------------

# Assign colors to growth values
bar_colors = []

for i in range(len(growth)):

    if i in top3_index:
        bar_colors.append("green")

    elif growth[i] < 0:
        bar_colors.append("red")

    else:
        bar_colors.append("lightgray")

plt.figure(figsize=(11, 5))

plt.bar(growth_years, growth, color=bar_colors)

plt.axhline(0, color="black", linewidth=0.8)

plt.title("Yearly Railway Track Growth")
plt.xlabel("Year")
plt.ylabel("Change in Total Tracks")

plt.xticks(range(0, len(growth_years), 4),
           growth_years[::4], rotation=45)

plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "yearly_track_growth.png"))

plt.show()
plt.close()


# ---------------------------------------------------------------------
# CHECK TRACK LENGTH DECREASE
# ---------------------------------------------------------------------

print("\nChecking decrease in each track type:")

for gauge in GAUGES:

    change = np.diff(df[gauge].values)

    decline_count = (change < 0).sum()

    biggest_drop = change.min()

    drop_year = growth_years[change.argmin()]

    print(f"{gauge}: decreased in {decline_count} years, "
          f"biggest drop {biggest_drop} in {drop_year}")


# ---------------------------------------------------------------------
# FINAL CONCLUSION
# ---------------------------------------------------------------------

first_broad = df["% Broad Gauge"].iloc[0]

last_broad = df["% Broad Gauge"].iloc[-1]

print(f"\nBroad Gauge share: {first_broad:.1f}% in "
      f"{df['Year'].iloc[0]} -> {last_broad:.1f}% in "
      f"{df['Year'].iloc[-1]}")

print("\nFINAL CONCLUSION:")

print("Is the railway system shifting towards one dominant track type?")

if last_broad > first_broad and last_broad > 50:

    print("YES. Broad Gauge is increasing and makes up most of the network.")
    print("Metre Gauge and Narrow Gauge have reduced over time.")

else:

    print("NO. The data does not show one track type clearly taking over.")


# =====================================================================
#                    END OF RAILWAY PROJECT
# =====================================================================
