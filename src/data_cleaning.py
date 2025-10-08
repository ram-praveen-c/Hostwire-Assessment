# src/data_cleaning.py

import pandas as pd

def clean_and_prepare_data(raw_data_path, cleaned_data_path, missing_value_strategy='impute'):
    """
    Loads raw data, cleans it, and pivots it to a wide format.

    Args:
        raw_data_path (str): Path to the raw data CSV.
        cleaned_data_path (str): Path to save the cleaned data.
        missing_value_strategy (str): 'impute' to fill with 0, 'drop' to remove students with any missing scores.
    """
    df = pd.read_csv(raw_data_path)

    # Convert score to numeric, coercing errors to NaN
    df['score'] = pd.to_numeric(df['score'], errors='coerce')
    
    # Handle duplicate submissions by keeping the first one
    df.drop_duplicates(subset=['student_id', 'assignment'], keep='first', inplace=True)

    if missing_value_strategy == 'impute':
        # Strategy 1: Fill missing scores with 0
        df['score'].fillna(0, inplace=True)
        print("Cleaned data by imputing missing scores with 0.")
    
    elif missing_value_strategy == 'drop':
        # Strategy 2: Identify and drop students with any NaN scores
        students_with_missing_data = df[df['score'].isnull()]['student_id'].unique()
        df = df[~df['student_id'].isin(students_with_missing_data)]
        df['score'].fillna(0, inplace=True) # Fill any remaining NaNs if logic requires, though there shouldn't be
        print(f"Cleaned data by dropping {len(students_with_missing_data)} student(s) with missing scores.")

    else:
        raise ValueError("Invalid missing_value_strategy. Choose 'impute' or 'drop'.")

    # Pivot the table to get a wide format
    df_wide = df.pivot_table(
        index='student_id',
        columns='assignment',
        values='score',
        aggfunc='first'
    ).fillna(0).reset_index()

    # Save the primary cleaned data (based on the chosen strategy for the main run)
    df_wide.to_csv(cleaned_data_path, index=False)
    
    return df_wide, df