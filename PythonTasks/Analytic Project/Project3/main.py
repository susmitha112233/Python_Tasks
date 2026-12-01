# =====================================================================
#
#    ____   ____ ___ _____ _____ ___ ____  _   _   _   _ ___ _     _     ____  
#   / ___| / ___/ _ \_   _|_   _|_ _/ ___|| | | | | | | |_ _| |   | |   / ___| 
#   \___ \| |  | | | || |   | |  | |\___ \| |_| | | |_| || || |   | |   \___ \ 
#    ___) | |__| |_| || |   | |  | | ___) |  _  | |  _  || || |___| |___ ___) |
#   |____/ \____\___/ |_|   |_| |___|____/|_| |_| |_| |_|___|_____|_____|____/ 
#
#   ==================  HIGHLAND PEAKS  ===============================
# ====================================================================================================
# PROJECT NAME : SCOTTISH HILLS DATA ANALYSIS
# PROJECT TITLE: Exploring the Heights of Scottish Hills
# DATASET      : scottish_hills.csv
# TOOLS USED   : Pandas, NumPy, Matplotlib
#
# PROJECT DESCRIPTION:
# This project analyzes Scottish hill heights using five scenarios.
# It includes data loading, cleaning, filtering, feature creation,
# NumPy calculations, visualizations, saved graph images, and insights.
#
# IMPORTANT DATASET NOTE:
# The supplied CSV contains these columns:
# Hill Name, Height, Latitude, Longitude, Osgrid
# It does NOT contain a Region column. Therefore, region-wise analysis
# cannot be calculated from this file. The program creates clearly
# labelled alternative charts where region information is unavailable.
# ====================================================================================================


# ----------------------------------------------------------------------------------------------------
# IMPORTS
# ----------------------------------------------------------------------------------------------------
import os                       # Used to create the graphs folder and build file paths
import pandas as pd             # Used for loading, cleaning, filtering, and analyzing tabular data
import numpy as np              # Used for numerical calculations such as np.diff()
import matplotlib.pyplot as plt  # Used for creating and saving graphs


# ----------------------------------------------------------------------------------------------------
# PROJECT SETUP
# ----------------------------------------------------------------------------------------------------
# Get the folder where this main.py file is saved.
# Keep scottish_hills.csv in the same folder as main.py.
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))

# Create a graphs folder automatically if it does not already exist.
GRAPHS_FOLDER = os.path.join(BASE_FOLDER, "graphs")
os.makedirs(GRAPHS_FOLDER, exist_ok=True)

# Build the full path of the CSV file.
CSV_FILE = os.path.join(BASE_FOLDER, "scottish_hills.csv")


# ----------------------------------------------------------------------------------------------------
# SCENARIO 1: DATA LOADING AND BASIC CLEANING
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("SCENARIO 1: DATA LOADING AND BASIC CLEANING")
print("=" * 70)

# Load the CSV dataset into a Pandas DataFrame.
df = pd.read_csv(CSV_FILE)

# Display the first five records.
print("\nFirst 5 rows:")
print(df.head())

# Display all column names.
print("\nColumn names:")
print(df.columns.tolist())

# Display the dataset dimensions: number of rows and columns.
print("\nDataset shape (rows, columns):")
print(df.shape)

# Check missing values in the important columns.
print("\nMissing values:")
for column in ["Height", "Region"]:
    if column in df.columns:
        print(column, ":", df[column].isna().sum())
    else:
        print(column, ": Column is not available in this CSV.")

# Convert Height to numeric. Invalid values become NaN.
df["Height"] = pd.to_numeric(df["Height"], errors="coerce")

# Replace missing Height values with the mean Height.
height_mean = df["Height"].mean()
df["Height"] = df["Height"].fillna(height_mean)

# If Region exists, fill its missing values with the most common Region (mode).
if "Region" in df.columns:
    region_mode = df["Region"].mode()
    if not region_mode.empty:
        df["Region"] = df["Region"].fillna(region_mode.iloc[0])

print("\nData types after cleaning:")
print(df.dtypes)

print("\nMissing Height values after cleaning:")
print(df["Height"].isna().sum())


# ----------------------------------------------------------------------------------------------------
# SCENARIO 2: LINE GRAPH - HEIGHTS OF FIRST 10 HILLS
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("SCENARIO 2: LINE GRAPH - FIRST 10 HILLS")
print("=" * 70)

# Select Hill Name and Height, then take only the first 10 rows.
first_10_hills = df[["Hill Name", "Height"]].head(10).copy()

# Convert Height values into a NumPy array.
height_array_10 = first_10_hills["Height"].to_numpy()

# Create index values 0 to 9 for the X-axis.
index_array_10 = np.arange(len(height_array_10))

# Print the selected hills and their heights.
print(first_10_hills)

# Draw the line graph.
plt.figure(figsize=(10, 5))
plt.plot(index_array_10, height_array_10, marker="o")
plt.title("Heights of First 10 Scottish Hills")
plt.xlabel("Hill Index")
plt.ylabel("Height (metres)")
plt.xticks(index_array_10)
plt.grid(True)
plt.tight_layout()

# Save the graph inside the graphs folder.
plt.savefig(os.path.join(GRAPHS_FOLDER, "hill_heights_line.png"))
plt.show()
plt.close()


# ----------------------------------------------------------------------------------------------------
# SCENARIO 3: FILTERING AND BAR CHART - TALL HILLS
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("SCENARIO 3: FILTERING AND BAR CHART - TALL HILLS")
print("=" * 70)

# Filter the dataset to include hills with Height greater than 900 metres.
tall_hills = df[df["Height"] > 900].copy()

print("\nNumber of hills higher than 900 metres:", len(tall_hills))

# The original task asks for a count of tall hills per Region.
# Use that exact analysis only if the Region column exists.
if "Region" in df.columns:
    region_counts = tall_hills.groupby("Region").size().sort_values(ascending=False).head(10)
    x_values = region_counts.index.to_numpy()
    y_values = region_counts.to_numpy()

    plt.figure(figsize=(11, 6))
    plt.bar(x_values, y_values)
    plt.title("Top Regions with Hills Above 900 Metres")
    plt.xlabel("Region")
    plt.ylabel("Number of Hills")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "tall_hills_bar.png"))
    plt.show()
    plt.close()

    print("\nTall hills by Region:")
    print(region_counts)
else:
    # Alternative: Since Region is absent, show the 10 tallest hills instead.
    # This is a hill-wise comparison, NOT a region-wise comparison.
    print("\nRegion column is unavailable.")
    print("Alternative chart: Top 10 tallest hills by name.")

    top_10_tall_hills = tall_hills.nlargest(10, "Height")
    x_values = top_10_tall_hills["Hill Name"].to_numpy()
    y_values = top_10_tall_hills["Height"].to_numpy()

    plt.figure(figsize=(12, 6))
    plt.bar(x_values, y_values)
    plt.title("Top 10 Tallest Scottish Hills (Alternative)")
    plt.xlabel("Hill Name")
    plt.ylabel("Height (metres)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "tall_hills_bar.png"))
    plt.show()
    plt.close()

    print(top_10_tall_hills[["Hill Name", "Height"]])


# ----------------------------------------------------------------------------------------------------
# SCENARIO 4: PIE CHART - DISTRIBUTION
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("SCENARIO 4: PIE CHART - DISTRIBUTION")
print("=" * 70)

# The original task asks for the number of hills per Region.
# If Region is absent, use Height Category as a clearly labelled alternative.
if "Region" in df.columns:
    region_counts = df["Region"].value_counts().head(5)

    plt.figure(figsize=(8, 8))
    plt.pie(
        region_counts.to_numpy(),
        labels=region_counts.index.to_numpy(),
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Top 5 Regions by Number of Hills")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "region_distribution.png"))
    plt.show()
    plt.close()

    print("\nTop 5 regions:")
    print(region_counts)
else:
    print("\nRegion column is unavailable.")
    print("Alternative pie chart: Distribution of hills by Height Category.")

    # Create categories using the thresholds specified in the question.
    df["Height Category"] = np.select(
        [
            df["Height"] >= 1000,
            (df["Height"] >= 800) & (df["Height"] < 1000),
            df["Height"] < 800
        ],
        ["Very High", "High", "Moderate"],
        default="Unknown"
    )

    category_counts = df["Height Category"].value_counts()

    plt.figure(figsize=(8, 8))
    plt.pie(
        category_counts.to_numpy(),
        labels=category_counts.index.to_numpy(),
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Scottish Hills Distribution by Height Category (Alternative)")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "region_distribution.png"))
    plt.show()
    plt.close()

    print("\nHeight category counts:")
    print(category_counts)


# ----------------------------------------------------------------------------------------------------
# SCENARIO 5: ADVANCED ANALYSIS AND MULTIPLE GRAPHS
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("SCENARIO 5: ADVANCED ANALYSIS AND MULTIPLE GRAPHS")
print("=" * 70)

# PART 1: FEATURE CREATION
# Create Height Category using the exact conditions from the task.
df["Height Category"] = np.select(
    [
        df["Height"] >= 1000,
        (df["Height"] >= 800) & (df["Height"] < 1000),
        df["Height"] < 800
    ],
    ["Very High", "High", "Moderate"],
    default="Unknown"
)

print("\nSample data with Height Category:")
print(df[["Hill Name", "Height", "Height Category"]].head(10))


# PART 2: NUMPY ANALYSIS
# Convert the Height column into a NumPy array.
all_heights = df["Height"].to_numpy()

# np.diff() calculates the difference between each consecutive pair.
height_differences = np.diff(all_heights)

print("\nFirst 10 height differences using np.diff():")
print(height_differences[:10])

if len(height_differences) > 0:
    print("Maximum consecutive height difference:", np.max(height_differences))
    print("Minimum consecutive height difference:", np.min(height_differences))


# PART 3A: LINE GRAPH - HEIGHT TREND FOR ALL HILLS
# This graph follows the row order in the supplied CSV.
plt.figure(figsize=(12, 5))
plt.plot(np.arange(len(all_heights)), all_heights)
plt.title("Height Trend of All Scottish Hills")
plt.xlabel("Hill Index")
plt.ylabel("Height (metres)")
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(GRAPHS_FOLDER, "height_trend.png"))
plt.show()
plt.close()


# PART 3B: STACKED BAR CHART - HEIGHT CATEGORY
# The original task requests Height Category counts per Region.
# If Region is missing, show overall category counts as an alternative.
if "Region" in df.columns:
    category_region_counts = pd.crosstab(df["Region"], df["Height Category"])

    category_region_counts.plot(
        kind="bar",
        stacked=True,
        figsize=(12, 6)
    )
    plt.title("Height Category Count per Region")
    plt.xlabel("Region")
    plt.ylabel("Number of Hills")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "height_category_stacked.png"))
    plt.show()
    plt.close()
else:
    print("\nRegion column is unavailable.")
    print("Alternative chart: Overall count of each Height Category.")

    category_counts = df["Height Category"].value_counts()

    plt.figure(figsize=(8, 5))
    plt.bar(category_counts.index.to_numpy(), category_counts.to_numpy())
    plt.title("Number of Hills in Each Height Category (Alternative)")
    plt.xlabel("Height Category")
    plt.ylabel("Number of Hills")
    plt.tight_layout()
    plt.savefig(os.path.join(GRAPHS_FOLDER, "height_category_stacked.png"))
    plt.show()
    plt.close()


# PART 3C: HISTOGRAM - DISTRIBUTION OF HEIGHT
plt.figure(figsize=(10, 5))
plt.hist(all_heights, bins=15, edgecolor="black")
plt.title("Distribution of Scottish Hill Heights")
plt.xlabel("Height (metres)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(os.path.join(GRAPHS_FOLDER, "height_histogram.png"))
plt.show()
plt.close()


# ----------------------------------------------------------------------------------------------------
# PART 4: INSIGHTS AND FINAL CONCLUSION
# ----------------------------------------------------------------------------------------------------
print("\n" + "=" * 70)
print("FINAL INSIGHTS AND CONCLUSION")
print("=" * 70)

# Find the tallest hill using the maximum Height value.
tallest_hill = df.loc[df["Height"].idxmax()]
print("\nTallest hill:", tallest_hill["Hill Name"])
print("Tallest hill height:", tallest_hill["Height"], "metres")

# Find the most common Height Category.
most_common_category = df["Height Category"].value_counts().idxmax()
most_common_count = df["Height Category"].value_counts().max()
print("\nMost common Height Category:", most_common_category)
print("Number of hills in this category:", most_common_count)

# Display basic height statistics to help understand the distribution.
print("\nHeight statistics:")
print(df["Height"].describe())

# Explain the limitation of the supplied dataset.
if "Region" not in df.columns:
    print("\nREGION ANALYSIS LIMITATION:")
    print("The CSV does not contain a Region column.")
    print("Therefore, the tallest region and region distribution cannot be identified.")
    print("A dataset containing a Region column is required for those answers.")

print("\nCONCLUSION:")
print("The dataset allows analysis of hill heights, height categories, and their distribution.")
print("The tallest hill and the most common height category are displayed above.")
print("The histogram helps show how hill heights are distributed.")
print("Region-based conclusions require a Region column in the dataset.")

# List all graph files saved in the graphs folder.
print("\nGraphs saved in:", GRAPHS_FOLDER)
for graph_file in sorted(os.listdir(GRAPHS_FOLDER)):
    print("-", graph_file)

print("\nPROJECT COMPLETED SUCCESSFULLY!")
