
# ==========================================================
# PROJECT TITLE: IGN GAME REVIEWS - DATA ANALYTICS AND VISUALIZATION
# ==========================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# Find the folder where this Python file is saved
folder = Path(__file__).resolve().parent

# Load the ign.csv dataset
csv_file = folder / "ign.csv"

if not csv_file.exists():
    print("ERROR: ign.csv file not found!")
    print("Please place ign.csv in the same folder as main.py")

else:
    df = pd.read_csv(csv_file)

    # ------------------------------------------------------
    # SCENARIO 1: DATA LOADING & PREPROCESSING
    # ------------------------------------------------------

    print("\n========== SCENARIO 1: DATA LOADING & PREPROCESSING ==========")

    # Q1: Load the dataset using Pandas
    print("Dataset Loaded Successfully!")

    # Q2: Display first 5 rows, last 5 rows and dataset shape
    print("\nFirst 5 Rows:")
    print(df.head())

    print("\nLast 5 Rows:")
    print(df.tail())

    print("\nDataset Shape:")
    print(df.shape)

    # Q3: Remove the unnecessary column "Unnamed: 0"
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    print("\nColumn Names:")
    print(df.columns)

    # Q4: Check missing values in score, genre and platform
    print("\nMissing Values Before Cleaning:")
    print(df[["score", "genre", "platform"]].isnull().sum())

    # Q5: Handle missing values
    # Fill score with mean
    df["score"] = pd.to_numeric(df["score"], errors="coerce")

    score_mean = df["score"].mean()

    if pd.isna(score_mean):
        score_mean = 0

    df["score"] = df["score"].fillna(score_mean)

    # Fill genre with mode
    if df["genre"].mode().empty:
        df["genre"] = df["genre"].fillna("Unknown")
    else:
        df["genre"] = df["genre"].fillna(df["genre"].mode()[0])

    # Fill missing platform with Unknown
    df["platform"] = df["platform"].fillna("Unknown")

    print("\nMissing Values After Cleaning:")
    print(df[["score", "genre", "platform"]].isnull().sum())

    # Q6: Ensure correct data types
    # score -> float
    # release_year, release_month, release_day -> integer

    df["score"] = df["score"].astype(float)

    for col in ["release_year", "release_month", "release_day"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(0).astype(int)

    print("\nCleaned Data:")
    print(df.head())

    print("\nData Types:")
    print(df.dtypes)


    # ------------------------------------------------------
    # SCENARIO 2: LINE GRAPH - AVERAGE SCORE TREND
    # ------------------------------------------------------

    print("\n========== SCENARIO 2: AVERAGE SCORE TREND ==========")

    # Q1: Group data by release_year
    yearly_scores = df.groupby("release_year")["score"].mean()

    # Q2: Calculate average score per year
    yearly_scores = yearly_scores.sort_index()

    # Remove missing year (0)
    yearly_scores = yearly_scores[yearly_scores.index > 0]

    print("\nAverage Score Per Year:")
    print(yearly_scores)

    # Q3: Convert results into NumPy arrays
    years = yearly_scores.index.to_numpy()
    average_scores = yearly_scores.to_numpy()

    print("\nYears Array:")
    print(years)

    print("\nAverage Scores Array:")
    print(average_scores)

    # Q4: Plot a line graph
    plt.figure(figsize=(12, 6))
    plt.plot(years, average_scores, marker="o")

    # Q5: Add title and axis labels
    plt.title("Average Game Score Over Years")
    plt.xlabel("Release Year")
    plt.ylabel("Average Score")

    plt.grid(True)
    plt.tight_layout()

    # Q6: Save the graph
    plt.savefig(folder / "avg_score_trend.png")
    plt.show()


    # ------------------------------------------------------
    # SCENARIO 3: FILTERING + BAR CHART - TOP PLATFORMS
    # ------------------------------------------------------

    print("\n========== SCENARIO 3: TOP PLATFORMS ==========")

    # Q1: Filter dataset where score is greater than 7
    high_rated_games = df[df["score"] > 7]

    print("\nHigh-Rated Games:")
    print(high_rated_games.head())

    # Q2: Count high-rated games per platform
    platform_counts = high_rated_games.groupby("platform").size()

    print("\nHigh-Rated Games Per Platform:")
    print(platform_counts)

    # Q3: Select top 10 platforms
    top_10_platforms = platform_counts.sort_values(
        ascending=False
    ).head(10)

    print("\nTop 10 Platforms:")
    print(top_10_platforms)

    # Q4: Convert data into NumPy arrays
    platforms = top_10_platforms.index.to_numpy()
    game_counts = top_10_platforms.to_numpy()

    print("\nPlatforms Array:")
    print(platforms)

    print("\nGame Counts Array:")
    print(game_counts)

    # Q5: Plot a bar chart
    plt.figure(figsize=(12, 6))
    plt.bar(platforms, game_counts)

    # Q6: Rotate labels and add title and axis labels
    plt.title("Top 10 Platforms with High-Rated Games")
    plt.xlabel("Platform")
    plt.ylabel("Number of Games")

    plt.xticks(rotation=45)
    plt.tight_layout()

    # Save graph
    plt.savefig(folder / "top_platforms_bar.png")
    plt.show()


    # ------------------------------------------------------
    # SCENARIO 4: AGGREGATION + PIE CHART - GENRE DISTRIBUTION
    # ------------------------------------------------------

    print("\n========== SCENARIO 4: GENRE DISTRIBUTION ==========")

    # Q1: Count the number of games per genre
    genre_counts = df.groupby("genre").size().sort_values(ascending=False)

    print("\nGames Per Genre:")
    print(genre_counts)

    # Q2: Select top 5 genres
    top_5_genres = genre_counts.head(5)

    print("\nTop 5 Genres:")
    print(top_5_genres)

    # Q3: Prepare labels and values
    genre_labels = top_5_genres.index.to_numpy()
    genre_values = top_5_genres.to_numpy()

    print("\nGenre Labels:")
    print(genre_labels)

    print("\nGenre Values:")
    print(genre_values)

    # Q4: Plot a pie chart with percentage labels
    plt.figure(figsize=(8, 8))

    plt.pie(
        genre_values,
        labels=genre_labels,
        autopct="%1.1f%%",
        startangle=90
    )

    # Q5: Add title
    plt.title("Top 5 Game Genres Distribution")
    plt.tight_layout()

    # Save graph
    plt.savefig(folder / "genre_distribution.png")
    plt.show()


    # ------------------------------------------------------
    # SCENARIO 5: ADVANCED ANALYSIS + MULTIPLE GRAPHS
    # ------------------------------------------------------

    print("\n========== SCENARIO 5: ADVANCED ANALYSIS ==========")

    # Q1: Create score_category column
    # Score >= 9 = Excellent
    # Score >= 7 and < 9 = Good
    # Score < 7 = Average

    df["score_category"] = np.select(
        [
            df["score"] >= 9,
            df["score"] >= 7
        ],
        [
            "Excellent",
            "Good"
        ],
        default="Average"
    )

    print("\nScore Categories:")
    print(df[["score", "score_category"]].head(10))

    # Q2: Convert editors_choice Y to 1 and N to 0
    if "editors_choice" in df.columns:
        df["editors_choice"] = (
            df["editors_choice"]
            .astype(str)
            .str.upper()
            .str.strip()
            .map({"Y": 1, "N": 0})
            .fillna(0)
            .astype(int)
        )

    print("\nEditors Choice Converted:")
    if "editors_choice" in df.columns:
        print(df["editors_choice"].head(10))

    # Q3: Calculate yearly score growth using np.diff()
    yearly_average = df.groupby("release_year")["score"].mean()

    yearly_average = yearly_average.sort_index()

    # Remove year 0
    yearly_average = yearly_average[yearly_average.index > 0]

    yearly_array = yearly_average.to_numpy()

    score_growth = np.diff(yearly_array)

    print("\nYearly Average Scores:")
    print(yearly_average)

    print("\nYearly Score Growth Using np.diff():")
    print(score_growth)

    # Find highest score growth
    if len(score_growth) > 0:
        max_index = np.argmax(score_growth)

        print("\nHighest Score Growth:")
        print("From Year:", yearly_average.index[max_index])
        print("To Year:", yearly_average.index[max_index + 1])
        print("Growth:", score_growth[max_index])

    # Q4: Plot line graph for average scores
    plt.figure(figsize=(12, 6))

    plt.plot(
        yearly_average.index,
        yearly_average.values,
        marker="o"
    )

    plt.title("Average Game Score Over Years")
    plt.xlabel("Release Year")
    plt.ylabel("Average Score")

    plt.grid(True)
    plt.tight_layout()

    # Save graph
    plt.savefig(folder / "score_trend.png")
    plt.show()

    # Q5: Plot stacked bar chart for score categories per year
    valid_years = df[df["release_year"] > 0]

    category_counts = pd.crosstab(
        valid_years["release_year"],
        valid_years["score_category"]
    )

    print("\nScore Category Counts Per Year:")
    print(category_counts)

    category_counts.plot(
        kind="bar",
        stacked=True,
        figsize=(12, 6)
    )

    plt.title("Score Category Distribution Per Year")
    plt.xlabel("Release Year")
    plt.ylabel("Number of Games")

    plt.xticks(rotation=90)
    plt.tight_layout()

    # Save graph
    plt.savefig(folder / "score_category_stacked.png")
    plt.show()

    # Q6: Plot histogram for score distribution
    plt.figure(figsize=(10, 6))

    plt.hist(df["score"], bins=10)

    plt.title("Distribution of Game Scores")
    plt.xlabel("Score")
    plt.ylabel("Number of Games")

    plt.grid(True)
    plt.tight_layout()

    # Save graph
    plt.savefig(folder / "score_distribution.png")
    plt.show()


    # ------------------------------------------------------
    # FINAL INSIGHTS
    # ------------------------------------------------------

    print("\n========== FINAL INSIGHTS ==========")

    # Insight 1: Find year with highest average score
    if not yearly_average.empty:
        highest_score_year = yearly_average.idxmax()
        highest_average_score = yearly_average.max()

        print("\nYear with Highest Average Score:")
        print(highest_score_year)

        print("Highest Average Score:")
        print(round(highest_average_score, 2))

    # Insight 2: Check whether high scores increased over time
    high_score_counts = df[df["release_year"] > 0].groupby(
        "release_year"
    )["score"].apply(lambda x: (x >= 9).sum())

    print("\nGames with Score 9 or Above Per Year:")
    print(high_score_counts)

    if len(high_score_counts) >= 2:
        if high_score_counts.iloc[-1] > high_score_counts.iloc[0]:
            print("High-scoring game count increased.")
        elif high_score_counts.iloc[-1] < high_score_counts.iloc[0]:
            print("High-scoring game count decreased.")
        else:
            print("High-scoring game count remained the same.")

    # Insight 3: Compare Editors Choice scores
    if "editors_choice" in df.columns:

        editor_scores = df.groupby("editors_choice")["score"].mean()

        print("\nAverage Score by Editors Choice:")
        print(editor_scores)

        if 1 in editor_scores.index and 0 in editor_scores.index:
            if editor_scores[1] > editor_scores[0]:
                print("Editors Choice games have higher average scores.")
            elif editor_scores[1] < editor_scores[0]:
                print("Non-Editors Choice games have higher average scores.")
            else:
                print("Both groups have the same average score.")

    # Final conclusion
    print("\nFinal Conclusion:")
    print("IGN dataset analysis completed successfully.")
    print("We analyzed game scores, platforms, genres, yearly trends,")
    print("score categories and Editors Choice reviews.")

    print("\n========== ALL SCENARIOS COMPLETED ==========")
