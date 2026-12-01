# =====================================================================
#
#    _   _  ___  _   _ ____  _____   ____    _    _     _____ ____  
#   | | | |/ _ \| | | / ___|| ____| / ___|  / \  | |   | ____/ ___| 
#   | |_| | | | | | | \___ \|  _|   \___ \ / _ \ | |   |  _| \___ \ 
#   |  _  | |_| | |_| |___) | |___   ___) / ___ \| |___| |___ ___) |
#   |_| |_|\___/ \___/|____/|_____| |____/_/   \_\_____|_____|____/ 
#
#   ==================  BRICKS & VALUATIONS  ==========================
# ==================================================================================================
# PROJECT NAME : HOUSE SALES DATA ANALYSIS
# DATASET      : kc_house_data.csv
# LANGUAGE     : Python
# IDE          : Python IDLE
#
# PROJECT DESCRIPTION:
# This project analyzes house sales data using Pandas, NumPy and Matplotlib.
# It covers data loading, cleaning, filtering, grouping, feature creation,
# numerical analysis and different types of graphs.
#
# IMPORTANT:
# 1. Keep this main.py file and kc_house_data.csv in the SAME folder.
# 2. Run this program using Python IDLE (Run -> Run Module or press F5).
# 3. All graph images will be saved automatically inside the "graphs" folder.
# ==================================================================================================


# --------------------------------------------------------------------------------------------------
# IMPORTS
# --------------------------------------------------------------------------------------------------

import pandas as pd                  # Used to load, clean, filter and analyze tabular data.
import numpy as np                   # Used for numerical calculations and NumPy arrays.
import matplotlib.pyplot as plt     # Used to create graphs and charts.
import os                            # Used to create the graphs folder and build file paths.


# --------------------------------------------------------------------------------------------------
# PROJECT SETUP
# --------------------------------------------------------------------------------------------------

# Create a folder named "graphs" if it does not already exist.
# exist_ok=True prevents an error if the folder is already present.
os.makedirs("graphs", exist_ok=True)

# Read the CSV file. The CSV file must be in the same folder as this Python file.
df = pd.read_csv("kc_house_data.csv")

print("\n" + "=" * 75)
print("                 HOUSE SALES DATA ANALYSIS")
print("=" * 75)


# ==================================================================================================
# SCENARIO 1: DATA LOADING AND BASIC CLEANING
# ==================================================================================================

print("\nSCENARIO 1: DATA LOADING AND BASIC CLEANING")

# Display the first five rows to understand the dataset.
print("\nFirst 5 rows:")
print(df.head())

# Display all column names available in the dataset.
print("\nColumn names:")
print(df.columns.tolist())

# Display the number of rows and columns.
print("\nDataset shape (rows, columns):")
print(df.shape)

# Display the data types of all columns.
print("\nData types:")
print(df.dtypes)

# These are the four columns specified in the task.
required_columns = ["bedrooms", "bathrooms", "sqft_living", "price"]

# Check that all required columns are present before cleaning.
for column in required_columns:
    if column not in df.columns:
        raise KeyError("Required column is missing from the CSV file: " + column)

# Display missing-value counts before filling them.
print("\nMissing values before cleaning:")
print(df[required_columns].isnull().sum())

# Convert the required columns to numeric values.
# Any text value that cannot be converted becomes NaN.
for column in required_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Fill bedrooms with the most frequently occurring value (mode).
bedrooms_mode = df["bedrooms"].mode()
if not bedrooms_mode.empty:
    df["bedrooms"] = df["bedrooms"].fillna(bedrooms_mode.iloc[0])

# Fill bathrooms, sqft_living and price with their respective mean values.
for column in ["bathrooms", "sqft_living", "price"]:
    column_mean = df[column].mean()
    if pd.notna(column_mean):
        df[column] = df[column].fillna(column_mean)

# Display missing-value counts after cleaning.
print("\nMissing values after cleaning:")
print(df[required_columns].isnull().sum())

print("\nScenario 1 completed successfully.")


# ==================================================================================================
# SCENARIO 2: LINE GRAPH - FIRST 10 HOUSE PRICES
# ==================================================================================================

print("\nSCENARIO 2: LINE GRAPH - FIRST 10 HOUSE PRICES")

# Select only the id and price columns, and take the first 10 records.
first_10 = df[["id", "price"]].head(10).copy()

print("\nFirst 10 house IDs and prices:")
print(first_10)

# Convert the price column into a NumPy array.
price_array_10 = first_10["price"].to_numpy()

# Create x-axis values from 0 to 9.
row_index = np.arange(len(price_array_10))

# Create the line graph.
plt.figure(figsize=(10, 5))
plt.plot(row_index, price_array_10, marker="o", linewidth=2)
plt.title("House Prices - First 10 Records")
plt.xlabel("Row Index")
plt.ylabel("House Price ($)")
plt.xticks(row_index)
plt.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()

# Save the graph inside the graphs folder.
plt.savefig(os.path.join("graphs", "house_prices_line.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/house_prices_line.png")
print("\nScenario 2 completed successfully.")


# ==================================================================================================
# SCENARIO 3: FILTERING AND BAR CHART - EXPENSIVE HOUSES
# ==================================================================================================

print("\nSCENARIO 3: FILTERING AND BAR CHART - EXPENSIVE HOUSES")

# Filter houses whose price is greater than $1,000,000.
expensive_houses = df[df["price"] > 1000000].copy()

print("\nNumber of houses priced above $1,000,000:")
print(len(expensive_houses))

# Count expensive houses in each bedroom category.
bedroom_counts = expensive_houses["bedrooms"].value_counts().sort_values(ascending=False)

# Select the top bedroom categories (up to 10).
top_bedroom_counts = bedroom_counts.head(10)

print("\nTop bedroom categories among expensive houses:")
print(top_bedroom_counts)

# Convert bedroom labels and counts into NumPy arrays.
bedroom_labels = top_bedroom_counts.index.to_numpy()
bedroom_values = top_bedroom_counts.to_numpy()

# Create the bar chart.
plt.figure(figsize=(10, 5))
plt.bar(bedroom_labels.astype(str), bedroom_values)
plt.title("Expensive Houses by Number of Bedrooms")
plt.xlabel("Number of Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(rotation=45)
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

# Save the bar chart.
plt.savefig(os.path.join("graphs", "expensive_houses_bar.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/expensive_houses_bar.png")
print("\nScenario 3 completed successfully.")


# ==================================================================================================
# SCENARIO 4: PIE CHART - BEDROOM DISTRIBUTION
# ==================================================================================================

print("\nSCENARIO 4: PIE CHART - BEDROOM DISTRIBUTION")

# Count the number of houses in each bedroom category.
all_bedroom_counts = df["bedrooms"].value_counts().sort_values(ascending=False)

# Select the top 5 bedroom categories.
top_5_bedrooms = all_bedroom_counts.head(5)

print("\nTop 5 bedroom categories:")
print(top_5_bedrooms)

# Prepare labels and values for the pie chart.
pie_labels = top_5_bedrooms.index.astype(str).to_numpy()
pie_values = top_5_bedrooms.to_numpy()

# Create the pie chart.
plt.figure(figsize=(8, 8))
plt.pie(
    pie_values,
    labels=pie_labels,
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Top 5 Bedroom Categories - House Distribution")
plt.tight_layout()

# Save the pie chart.
plt.savefig(os.path.join("graphs", "bedroom_distribution.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/bedroom_distribution.png")
print("\nScenario 4 completed successfully.")


# ==================================================================================================
# SCENARIO 5: ADVANCED ANALYSIS AND MULTIPLE GRAPHS
# ==================================================================================================

print("\nSCENARIO 5: ADVANCED ANALYSIS AND MULTIPLE GRAPHS")


# --------------------------------------------------------------------------------------------------
# PART 1: FEATURE CREATION - PRICE CATEGORY
# --------------------------------------------------------------------------------------------------

# Create a function to classify each house based on its price.
def classify_price(price):
    if price >= 1000000:
        return "Luxury"
    elif price >= 500000:
        return "Mid Range"
    else:
        return "Affordable"


# Apply the function to create a new column named Price Category.
df["Price Category"] = df["price"].apply(classify_price)

print("\nPrice category counts:")
print(df["Price Category"].value_counts())


# --------------------------------------------------------------------------------------------------
# PART 2: NUMPY ANALYSIS - PRICE DIFFERENCES
# --------------------------------------------------------------------------------------------------

# Convert the complete price column into a NumPy array.
all_prices = df["price"].to_numpy()

# np.diff() calculates the difference between consecutive values.
# The result follows the existing row order in the CSV; it is not a time-based price change.
price_differences = np.diff(all_prices)

print("\nFirst 10 consecutive price differences:")
print(price_differences[:10])

print("\nAverage consecutive price difference: $", np.mean(price_differences))
print("Maximum consecutive price difference: $", np.max(price_differences))
print("Minimum consecutive price difference: $", np.min(price_differences))


# --------------------------------------------------------------------------------------------------
# PART 3A: LINE GRAPH - PRICE TREND FOR ALL HOUSES
# --------------------------------------------------------------------------------------------------

# Use row index because the task asks for a price trend across all house records.
all_house_index = np.arange(len(all_prices))

plt.figure(figsize=(12, 5))
plt.plot(all_house_index, all_prices, linewidth=1)
plt.title("House Price Trend for All Records")
plt.xlabel("House Record Index")
plt.ylabel("House Price ($)")
plt.grid(True, linestyle="--", alpha=0.4)
plt.tight_layout()

# Save the graph with the requested filename.
plt.savefig(os.path.join("graphs", "price_trend.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/price_trend.png")


# --------------------------------------------------------------------------------------------------
# PART 3B: STACKED BAR CHART - PRICE CATEGORY PER BEDROOM
# --------------------------------------------------------------------------------------------------

# Group the data by bedroom count and price category.
# unstack() converts the price categories into separate columns for a stacked chart.
category_by_bedrooms = pd.crosstab(df["bedrooms"], df["Price Category"])

print("\nPrice category counts for each bedroom category:")
print(category_by_bedrooms)

# Draw a stacked bar chart.
category_by_bedrooms.plot(
    kind="bar",
    stacked=True,
    figsize=(12, 6)
)
plt.title("Price Category Distribution by Number of Bedrooms")
plt.xlabel("Number of Bedrooms")
plt.ylabel("Number of Houses")
plt.xticks(rotation=0)
plt.legend(title="Price Category")
plt.tight_layout()

# Save the stacked bar chart.
plt.savefig(os.path.join("graphs", "price_category_stacked.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/price_category_stacked.png")


# --------------------------------------------------------------------------------------------------
# PART 3C: HISTOGRAM - HOUSE PRICE DISTRIBUTION
# --------------------------------------------------------------------------------------------------

plt.figure(figsize=(10, 5))
plt.hist(df["price"].dropna().to_numpy(), bins=30, edgecolor="black")
plt.title("Distribution of House Prices")
plt.xlabel("House Price ($)")
plt.ylabel("Frequency")
plt.grid(axis="y", linestyle="--", alpha=0.4)
plt.tight_layout()

# Save the histogram.
plt.savefig(os.path.join("graphs", "price_histogram.png"), dpi=300)
plt.show()
plt.close()

print("Saved: graphs/price_histogram.png")


# --------------------------------------------------------------------------------------------------
# PART 4: INSIGHTS
# --------------------------------------------------------------------------------------------------

print("\n" + "=" * 75)
print("                         PROJECT INSIGHTS")
print("=" * 75)

# Among houses costing more than $1,000,000, find which bedroom category
# has the highest average price.
if not expensive_houses.empty:
    average_expensive_price = (
        expensive_houses.groupby("bedrooms")["price"].mean().sort_values(ascending=False)
    )
    print("\n1. Bedroom category with the highest average price among expensive houses:")
    print(average_expensive_price.head(1))
else:
    print("\n1. No houses above $1,000,000 were found in the dataset.")

# Find the most common price category.
most_common_category = df["Price Category"].value_counts().idxmax()
most_common_count = df["Price Category"].value_counts().max()

print("\n2. Most common price category:")
print(most_common_category, "-", most_common_count, "houses")

# Calculate skewness to describe the shape of the price distribution.
price_skewness = df["price"].skew()

print("\n3. House price distribution:")
print("Skewness:", round(price_skewness, 3))

if price_skewness > 0.5:
    print("The distribution is right-skewed: a smaller number of high-priced houses")
    print("extend the distribution towards the higher-price side.")
elif price_skewness < -0.5:
    print("The distribution is left-skewed.")
else:
    print("The distribution is approximately symmetric based on the skewness value.")

# Compare average prices by bedroom count for an additional useful observation.
print("\nAverage house price by bedroom category:")
print(df.groupby("bedrooms")["price"].mean().sort_values(ascending=False))

# Final summary of the dataset.
print("\nDataset contains", len(df), "house records.")
print("All requested graphs have been saved in the 'graphs' folder.")

print("\n" + "=" * 75)
print("             HOUSE SALES DATA ANALYSIS COMPLETED")
print("=" * 75)

# ==================================================================================================
# END OF PROJECT
# ==================================================================================================
