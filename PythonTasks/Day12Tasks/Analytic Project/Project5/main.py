# =====================================================================
#
#     ____    _    ____     ____    _  _____  _
#    / ___|  / \  |  _ \   |  _ \  / \|_   _|/ \
#   | |     / _ \ | |_) |  | | | |/ _ \ | | / _ \
#   | |___ / ___ \|  _ <   | |_| / ___ \| |/ ___ \
#    \____/_/   \_\_| \_\  |____/_/   \_\_/_/   \_\
#
#   ==================  WHEELS & WORTH  ===============================
# =============================================================================
# PROJECT NAME : CAR DATA ANALYTICS
# PROJECT TITLE: USED CAR PRICE AND MARKET ANALYSIS
# DATASET      : cardata.csv
# TOOLS USED   : Python, Pandas, NumPy, Matplotlib
#
# PROJECT DESCRIPTION:
# This project analyzes used-car data to understand selling prices, fuel types,
# transmission, seller types, car age, kilometers driven, and depreciation.
#
# HOW TO RUN:
# 1. Keep this main.py file and cardata.csv in the same folder.
# 2. Install required libraries:
#       pip install pandas numpy matplotlib
# 3. Run this file using Python IDLE (Run -> Run Module / press F5).
# 4. All generated graph images will be saved in the "graphs" folder.
#
# NOTE:
# If your downloaded CSV is named "cardata (1).csv", this program can read
# that filename too. You can also rename it to "cardata.csv".
# =============================================================================


# =============================================================================
# IMPORTS
# =============================================================================

import os                       # Used to create the graphs folder
import pandas as pd             # Used for loading, cleaning and analyzing data
import numpy as np              # Used for numerical calculations and np.diff()
import matplotlib.pyplot as plt # Used to create graphs and charts


# =============================================================================
# PROJECT SETUP
# =============================================================================

# Create a folder named "graphs" if it does not already exist.
# All graph images generated in this project will be stored in this folder.
os.makedirs("graphs", exist_ok=True)

# Select the CSV file.
# The first filename is the recommended project filename.
# The second filename matches the uploaded dataset filename.
if os.path.exists("cardata.csv"):
    file_name = "cardata.csv"
elif os.path.exists("cardata (1).csv"):
    file_name = "cardata (1).csv"
else:
    raise FileNotFoundError(
        "CSV file not found. Keep cardata.csv in the same folder as main.py."
    )

# Load the CSV dataset into a Pandas DataFrame.
df = pd.read_csv(file_name)

print("=" * 70)
print("                 CAR DATA ANALYTICS PROJECT")
print("=" * 70)
print("Dataset loaded successfully:", file_name)


# =============================================================================
# SCENARIO 1: DATA LOADING AND BASIC CLEANING
# =============================================================================

print("\nSCENARIO 1: DATA LOADING AND BASIC CLEANING")
print("-" * 70)

# Display the first five rows of the dataset.
print("\nFirst 5 rows:")
print(df.head())

# Display the last five rows of the dataset.
print("\nLast 5 rows:")
print(df.tail())

# Display all column names.
print("\nColumn names:")
print(df.columns.tolist())

# Display the number of rows and columns.
print("\nShape of dataset (rows, columns):")
print(df.shape)

# Display the data type of every column.
print("\nData types:")
print(df.dtypes)

# Check missing values in the columns specified in the question.
required_columns = [
    "Selling_Price", "Present_Price", "Kms_Driven", "Fuel_Type"
]

print("\nMissing values before cleaning:")
print(df[required_columns].isnull().sum())

# Convert numeric columns into numeric data types.
# errors="coerce" changes invalid values into NaN so they can be handled.
numeric_columns = [
    "Selling_Price", "Present_Price", "Kms_Driven", "Year", "Owner"
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# Fill missing numeric values with the mean of the respective column.
for column in ["Selling_Price", "Present_Price", "Kms_Driven"]:
    df[column] = df[column].fillna(df[column].mean())

# Fill missing Fuel_Type values with the most frequently occurring fuel type.
if df["Fuel_Type"].isnull().any():
    fuel_mode = df["Fuel_Type"].mode()
    if not fuel_mode.empty:
        df["Fuel_Type"] = df["Fuel_Type"].fillna(fuel_mode.iloc[0])

# Fill missing Year and Owner values with their respective rounded means.
for column in ["Year", "Owner"]:
    if df[column].isnull().any():
        df[column] = df[column].fillna(round(df[column].mean()))

# Convert Year and Owner to integer after filling missing values.
df["Year"] = df["Year"].astype(int)
df["Owner"] = df["Owner"].astype(int)

# Display missing values after cleaning.
print("\nMissing values after cleaning:")
print(df.isnull().sum())

# Convert Selling_Price and Kms_Driven into NumPy arrays.
selling_price_array = df["Selling_Price"].to_numpy()
kms_driven_array = df["Kms_Driven"].to_numpy()

# Use NumPy to calculate minimum, maximum and average selling price.
print("\nSelling Price Statistics:")
print("Minimum Selling Price:", np.min(selling_price_array))
print("Maximum Selling Price:", np.max(selling_price_array))
print("Average Selling Price:", np.mean(selling_price_array))


# =============================================================================
# SCENARIO 2: SELLING PRICE TREND (LINE GRAPH)
# =============================================================================

print("\nSCENARIO 2: SELLING PRICE TREND - LINE GRAPH")
print("-" * 70)

# Select Car_Name and Selling_Price and take only the first 10 records.
first_10_cars = df[["Car_Name", "Selling_Price"]].head(10)

# Convert the selling prices into a NumPy array.
first_10_prices = first_10_cars["Selling_Price"].to_numpy()

# Create index values 0 to 9 for the X-axis.
row_index = np.arange(len(first_10_prices))

# Draw a line graph showing the selling prices of the first 10 cars.
plt.figure(figsize=(10, 5))
plt.plot(row_index, first_10_prices, marker="o")
plt.title("Selling Price Trend of First 10 Cars")
plt.xlabel("Car Row Index")
plt.ylabel("Selling Price")
plt.xticks(row_index)
plt.grid(True)
plt.tight_layout()
plt.savefig("graphs/selling_price_trend_first10.png")
plt.show()
plt.close()

print("Graph saved: graphs/selling_price_trend_first10.png")
print("\nFirst 10 cars and their selling prices:")
print(first_10_cars)


# =============================================================================
# SCENARIO 3: EXPENSIVE CARS ANALYSIS (FILTERING + BAR CHART)
# =============================================================================

print("\nSCENARIO 3: EXPENSIVE CARS ANALYSIS")
print("-" * 70)

# Filter cars whose Selling_Price is greater than 10.
expensive_cars = df[df["Selling_Price"] > 10].copy()

# Count expensive cars for each fuel type.
expensive_fuel_count = expensive_cars["Fuel_Type"].value_counts()

# Convert fuel type labels and counts into NumPy arrays.
fuel_labels = expensive_fuel_count.index.to_numpy()
fuel_counts = expensive_fuel_count.to_numpy()

# Plot the number of expensive cars by fuel type.
plt.figure(figsize=(9, 5))
plt.bar(fuel_labels, fuel_counts)
plt.title("Expensive Cars by Fuel Type (Selling Price > 10)")
plt.xlabel("Fuel Type")
plt.ylabel("Number of Expensive Cars")
plt.tight_layout()
plt.savefig("graphs/expensive_cars_fuel_type.png")
plt.show()
plt.close()

print("Expensive cars found:", len(expensive_cars))
print("\nExpensive cars by fuel type:")
print(expensive_fuel_count)
print("Graph saved: graphs/expensive_cars_fuel_type.png")


# =============================================================================
# SCENARIO 4: FUEL TYPE DISTRIBUTION (PIE CHART)
# =============================================================================

print("\nSCENARIO 4: FUEL TYPE DISTRIBUTION")
print("-" * 70)

# Count the total number of cars in each fuel type.
fuel_distribution = df["Fuel_Type"].value_counts()

# Prepare labels and values for the pie chart.
fuel_pie_labels = fuel_distribution.index.to_numpy()
fuel_pie_values = fuel_distribution.to_numpy()

# Display the percentage distribution of fuel types.
plt.figure(figsize=(8, 7))
plt.pie(
    fuel_pie_values,
    labels=fuel_pie_labels,
    autopct="%1.1f%%",
    startangle=90
)
plt.title("Car Distribution by Fuel Type")
plt.tight_layout()
plt.savefig("graphs/fuel_type_distribution.png")
plt.show()
plt.close()

print("\nFuel type distribution:")
print(fuel_distribution)
print("Most common fuel type:", fuel_distribution.idxmax())
print("Graph saved: graphs/fuel_type_distribution.png")


# =============================================================================
# SCENARIO 5: PRESENT PRICE VS SELLING PRICE (SCATTER PLOT)
# =============================================================================

print("\nSCENARIO 5: PRESENT PRICE VS SELLING PRICE")
print("-" * 70)

# Select the Present_Price and Selling_Price columns.
# Drop rows with missing values in these two columns.
price_comparison = df[["Present_Price", "Selling_Price"]].dropna()

# Take the first 100 records as a smaller sample.
price_sample = price_comparison.head(100)

# Convert both columns into NumPy arrays.
present_price_array = price_sample["Present_Price"].to_numpy()
selling_price_sample_array = price_sample["Selling_Price"].to_numpy()

# Draw a scatter plot to compare present price and selling price.
plt.figure(figsize=(9, 5))
plt.scatter(present_price_array, selling_price_sample_array)
plt.title("Present Price vs Selling Price (First 100 Cars)")
plt.xlabel("Present Price")
plt.ylabel("Selling Price")
plt.grid(True)
plt.tight_layout()
plt.savefig("graphs/present_vs_selling_price.png")
plt.show()
plt.close()

# Calculate correlation for the complete cleaned dataset.
# A positive value indicates that the two prices tend to increase together.
price_correlation = df["Present_Price"].corr(df["Selling_Price"])

print("Correlation between Present Price and Selling Price:",
      round(price_correlation, 3))

if price_correlation > 0:
    print("Insight: There is a positive relationship between the two prices.")
elif price_correlation < 0:
    print("Insight: There is a negative relationship between the two prices.")
else:
    print("Insight: No linear relationship was found.")

print("Graph saved: graphs/present_vs_selling_price.png")


# =============================================================================
# SCENARIO 6: CAR AGE CATEGORY ANALYSIS + BAR CHART
# =============================================================================

print("\nSCENARIO 6: CAR AGE CATEGORY ANALYSIS")
print("-" * 70)

# Create a new column named Car Age Category using the Year column.
# Year >= 2015       -> New
# Year from 2010-14  -> Medium
# Year before 2010   -> Old
df["Car Age Category"] = np.where(
    df["Year"] >= 2015,
    "New",
    np.where(df["Year"] >= 2010, "Medium", "Old")
)

# Count the number of cars in each age category.
age_category_count = df["Car Age Category"].value_counts()

# Convert category names and counts into NumPy arrays.
age_labels = age_category_count.index.to_numpy()
age_counts = age_category_count.to_numpy()

# Plot a bar chart for car age categories.
plt.figure(figsize=(8, 5))
plt.bar(age_labels, age_counts)
plt.title("Number of Cars by Car Age Category")
plt.xlabel("Car Age Category")
plt.ylabel("Number of Cars")
plt.tight_layout()
plt.savefig("graphs/car_age_category.png")
plt.show()
plt.close()

print("\nCar age category counts:")
print(age_category_count)
print("Graph saved: graphs/car_age_category.png")


# =============================================================================
# SCENARIO 7: KILOMETERS DRIVEN DISTRIBUTION (HISTOGRAM)
# =============================================================================

print("\nSCENARIO 7: KILOMETERS DRIVEN DISTRIBUTION")
print("-" * 70)

# Convert Kms_Driven into a NumPy array.
kms_array = df["Kms_Driven"].to_numpy()

# Plot a histogram to understand how kilometers driven are distributed.
plt.figure(figsize=(9, 5))
plt.hist(kms_array, bins=10, edgecolor="black")
plt.title("Distribution of Kilometers Driven")
plt.xlabel("Kilometers Driven")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("graphs/kms_driven_histogram.png")
plt.show()
plt.close()

print("Average kilometers driven:", round(np.mean(kms_array), 2))
print("Graph saved: graphs/kms_driven_histogram.png")


# =============================================================================
# SCENARIO 8: TRANSMISSION-WISE SELLING PRICE COMPARISON
# =============================================================================

print("\nSCENARIO 8: TRANSMISSION-WISE SELLING PRICE COMPARISON")
print("-" * 70)

# Group the dataset by Transmission and calculate average Selling_Price.
transmission_average = df.groupby("Transmission")["Selling_Price"].mean()

# Convert transmission labels and average prices into NumPy arrays.
transmission_labels = transmission_average.index.to_numpy()
transmission_prices = transmission_average.to_numpy()

# Plot average selling price for each transmission type.
plt.figure(figsize=(8, 5))
plt.bar(transmission_labels, transmission_prices)
plt.title("Average Selling Price by Transmission")
plt.xlabel("Transmission")
plt.ylabel("Average Selling Price")
plt.tight_layout()
plt.savefig("graphs/transmission_average_selling_price.png")
plt.show()
plt.close()

print("\nAverage selling price by transmission:")
print(transmission_average)
print("Higher average selling price:", transmission_average.idxmax())
print("Graph saved: graphs/transmission_average_selling_price.png")


# =============================================================================
# SCENARIO 9: SELLER TYPE ANALYSIS
# =============================================================================

print("\nSCENARIO 9: SELLER TYPE ANALYSIS")
print("-" * 70)

# Count how many cars are sold by each seller type.
seller_count = df["Seller_Type"].value_counts()

# Convert seller names and counts into NumPy arrays.
seller_labels = seller_count.index.to_numpy()
seller_values = seller_count.to_numpy()

# Plot a bar chart comparing seller types.
plt.figure(figsize=(8, 5))
plt.bar(seller_labels, seller_values)
plt.title("Number of Cars by Seller Type")
plt.xlabel("Seller Type")
plt.ylabel("Number of Cars")
plt.tight_layout()
plt.savefig("graphs/seller_type_analysis.png")
plt.show()
plt.close()

print("\nSeller type counts:")
print(seller_count)
print("Most common seller type:", seller_count.idxmax())
print("Graph saved: graphs/seller_type_analysis.png")


# =============================================================================
# SCENARIO 10: ADVANCED ANALYSIS + MULTIPLE GRAPHS
# =============================================================================

print("\nSCENARIO 10: ADVANCED ANALYSIS")
print("-" * 70)

# -----------------------------
# PART 1: FEATURE CREATION
# -----------------------------

# Create Price Difference to estimate depreciation.
# Price Difference = Present_Price - Selling_Price
df["Price Difference"] = df["Present_Price"] - df["Selling_Price"]

print("\nPrice Difference column created successfully.")

# -----------------------------
# PART 2: NUMPY ANALYSIS
# -----------------------------

# Convert Selling_Price into a NumPy array.
all_selling_prices = df["Selling_Price"].to_numpy()

# np.diff() calculates the difference between consecutive selling prices.
# The result has one fewer value than the original array.
selling_price_changes = np.diff(all_selling_prices)

# Convert Price Difference into a NumPy array.
depreciation_array = df["Price Difference"].to_numpy()

# Calculate average, maximum and minimum depreciation.
average_depreciation = np.mean(depreciation_array)
maximum_depreciation = np.max(depreciation_array)
minimum_depreciation = np.min(depreciation_array)

print("\nSelling price changes between consecutive rows (first 10):")
print(selling_price_changes[:10])

print("\nDepreciation Statistics:")
print("Average Depreciation:", round(average_depreciation, 2))
print("Maximum Depreciation:", round(maximum_depreciation, 2))
print("Minimum Depreciation:", round(minimum_depreciation, 2))

# -----------------------------
# PART 3A: LINE GRAPH
# -----------------------------

# Plot selling price trend for all cars using their row index.
plt.figure(figsize=(10, 5))
plt.plot(np.arange(len(all_selling_prices)), all_selling_prices)
plt.title("Selling Price Trend for All Cars")
plt.xlabel("Car Row Index")
plt.ylabel("Selling Price")
plt.tight_layout()
plt.savefig("graphs/all_cars_selling_price_trend.png")
plt.show()
plt.close()

# -----------------------------
# PART 3B: BAR CHART
# -----------------------------

# Group by Fuel_Type and calculate average Selling_Price.
fuel_average_price = df.groupby("Fuel_Type")["Selling_Price"].mean()

# Convert the grouped results into NumPy arrays.
fuel_average_labels = fuel_average_price.index.to_numpy()
fuel_average_values = fuel_average_price.to_numpy()

# Plot average selling price for each fuel type.
plt.figure(figsize=(9, 5))
plt.bar(fuel_average_labels, fuel_average_values)
plt.title("Average Selling Price by Fuel Type")
plt.xlabel("Fuel Type")
plt.ylabel("Average Selling Price")
plt.tight_layout()
plt.savefig("graphs/average_selling_price_by_fuel.png")
plt.show()
plt.close()

# -----------------------------
# PART 3C: HISTOGRAM
# -----------------------------

# Plot the distribution of selling prices.
plt.figure(figsize=(9, 5))
plt.hist(all_selling_prices, bins=10, edgecolor="black")
plt.title("Distribution of Selling Prices")
plt.xlabel("Selling Price")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig("graphs/selling_price_histogram.png")
plt.show()
plt.close()

# -----------------------------
# PART 4: INSIGHTS
# -----------------------------

# Find the fuel type with the highest average selling price.
highest_fuel = fuel_average_price.idxmax()
highest_fuel_price = fuel_average_price.max()

# Find the transmission type with the highest average selling price.
highest_transmission = transmission_average.idxmax()

# Find average selling price for each car age category.
age_average_price = df.groupby("Car Age Category")["Selling_Price"].mean()

# Find which age category has the highest average selling price.
highest_age_category = age_average_price.idxmax()

# Find the most common price range by using the median as a simple split.
median_selling_price = df["Selling_Price"].median()
lower_price_count = (df["Selling_Price"] <= median_selling_price).sum()
higher_price_count = (df["Selling_Price"] > median_selling_price).sum()

print("\nFINAL PROJECT INSIGHTS")
print("-" * 70)

print("1. Fuel type with highest average selling price:",
      highest_fuel, "-", round(highest_fuel_price, 2))

print("2. Transmission with higher average selling price:",
      highest_transmission)

print("\nAverage selling price by transmission:")
print(transmission_average.round(2))

print("\n3. Average selling price by car age category:")
print(age_average_price.round(2))
print("Age category with the highest average selling price:",
      highest_age_category)

print("\n4. Selling price distribution:")
print("Median selling price:", round(median_selling_price, 2))
print("Cars at or below median:", lower_price_count)
print("Cars above median:", higher_price_count)

# Compare average prices for old and new cars when both categories exist.
if "Old" in age_average_price.index and "New" in age_average_price.index:
    if age_average_price["Old"] < age_average_price["New"]:
        print("Insight: Old cars have a lower average selling price than new cars.")
    else:
        print("Insight: Old cars do not have a lower average selling price "
              "than new cars in this dataset.")

# -----------------------------
# SAVE CLEANED DATASET
# -----------------------------

# Save the cleaned dataset with newly created feature columns.
df.to_csv("cleaned_cardata.csv", index=False)
print("\nCleaned dataset saved as: cleaned_cardata.csv")

# -----------------------------
# PROJECT COMPLETION
# -----------------------------

print("\n" + "=" * 70)
print("              CAR DATA ANALYTICS COMPLETED")
print("=" * 70)
print("All graph images are saved inside the 'graphs' folder.")
print("Cleaned dataset: cleaned_cardata.csv")
print("Total scenarios completed: 10")
print("Thank you!")
