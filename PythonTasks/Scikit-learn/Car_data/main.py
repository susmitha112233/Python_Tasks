# ------------------------------------------------------------
# CAR PRICE PREDICTION USING MACHINE LEARNING
# Dataset: cardata.csv
# Target column: Selling_Price
# ------------------------------------------------------------

# Importing required libraries
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

# Importing seven regression algorithms
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor,
    ExtraTreesRegressor
)
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import SVR

# Importing evaluation metrics
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ------------------------------------------------------------
# STEP 1: LOAD THE DATASET
# ------------------------------------------------------------

# Read the CSV dataset
df = pd.read_csv("cardata.csv")

print("First five records:")
print(df.head())

print("\nDataset shape:")
print(df.shape)

print("\nDataset information:")
df.info()


# ------------------------------------------------------------
# STEP 2: DATA PREPROCESSING
# ------------------------------------------------------------

# Remove duplicate records
df = df.drop_duplicates()

# Separate input features and target output
X = df.drop(columns=["Selling_Price"])
y = df["Selling_Price"]

# Identify numerical and categorical columns
numeric_features = X.select_dtypes(include=["number"]).columns
categorical_features = X.select_dtypes(include=["object", "str"]).columns

# Numerical preprocessing
numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

# Categorical preprocessing
categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(handle_unknown="ignore"))
])

# Apply preprocessing to the correct columns
preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features)
])


# ------------------------------------------------------------
# STEP 3: SPLIT THE DATASET
# ------------------------------------------------------------

# 80% data for training and 20% data for testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# ------------------------------------------------------------
# STEP 4: CREATE SEVEN REGRESSION MODELS
# ------------------------------------------------------------

models = {
    "Linear Regression": LinearRegression(),

    "Decision Tree Regressor": DecisionTreeRegressor(
        random_state=42
    ),

    "Random Forest Regressor": RandomForestRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    ),

    "KNN Regressor": KNeighborsRegressor(
        n_neighbors=5
    ),

    "Support Vector Regression": SVR(
        kernel="rbf"
    ),

    "Gradient Boosting Regressor": GradientBoostingRegressor(
        random_state=42
    ),

    "Extra Trees Regressor": ExtraTreesRegressor(
        n_estimators=100,
        random_state=42,
        n_jobs=-1
    )
}


# ------------------------------------------------------------
# STEP 5: TRAIN, PREDICT AND EVALUATE EACH MODEL
# ------------------------------------------------------------

results = []

for model_name, model in models.items():

    print("\n--------------------------------------")
    print("Algorithm:", model_name)

    # Create preprocessing and model pipeline
    pipeline = Pipeline(steps=[
        ("preprocessing", preprocessor),
        ("model", model)
    ])

    # Train the model
    pipeline.fit(X_train, y_train)

    # Predict selling prices for test records
    y_pred = pipeline.predict(X_test)

    # Calculate evaluation metrics
    r2 = r2_score(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))

    print("R2 Score:", round(r2, 4))
    print("MAE:", round(mae, 4))
    print("RMSE:", round(rmse, 4))

    results.append({
        "Algorithm": model_name,
        "R2 Score": r2,
        "MAE": mae,
        "RMSE": rmse
    })


# ------------------------------------------------------------
# STEP 6: COMPARE ALL SEVEN ALGORITHMS
# ------------------------------------------------------------

results_df = pd.DataFrame(results)

# Higher R2 is better; lower MAE and RMSE are better
results_df = results_df.sort_values(
    by="R2 Score",
    ascending=False
)

print("\n======================================")
print("CAR PRICE PREDICTION - ALGORITHM COMPARISON")
print("======================================")
print(results_df.to_string(index=False))

# Save comparison results
results_df.to_csv("car_algorithm_comparison.csv", index=False)


# ------------------------------------------------------------
# STEP 7: DISPLAY THE BEST-PERFORMING MODEL
# ------------------------------------------------------------

best_model_name = results_df.iloc[0]["Algorithm"]

print("\nBest-performing algorithm based on R2 Score:")
print(best_model_name)

print("\nComparison results saved as car_algorithm_comparison.csv")
print("\nCar Price Prediction project completed successfully.")
