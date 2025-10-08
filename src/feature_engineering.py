import pandas as pd

def create_features(df_adjusted, df_long_original, output_path):
    """
    Creates features for the ML model.
    - Average homework and exam performance
    - Lateness indicator
    - Missing assignment count
    """
    features_df = df_adjusted[['student_id']].copy()
    
    # Basic performance features
    hw_cols = [col for col in df_adjusted.columns if 'Homework' in col]
    midterm_cols = [col for col in df_adjusted.columns if 'Midterm' in col and 'Makeup' not in col]
    
    features_df['avg_homework_score'] = df_adjusted[hw_cols].mean(axis=1)
    features_df['midterm_score'] = df_adjusted[midterm_cols].mean(axis=1)

    # Behavioral features from long format data
    lateness_counts = df_long_original[df_long_original['submission_type'] == 'late']['student_id'].value_counts()
    missing_counts = df_long_original[df_long_original['submission_type'] == 'missing']['student_id'].value_counts()

    features_df['lateness_frequency'] = features_df['student_id'].map(lateness_counts).fillna(0)
    features_df['missing_assignments'] = features_df['student_id'].map(missing_counts).fillna(0)
    
    # Combine with the target variable (final grade)
    final_grades = df_adjusted['curved_final_grade']
    features_df = features_df.merge(pd.DataFrame({'student_id': df_adjusted['student_id'], 'final_grade_target': final_grades}), on='student_id')

    features_df.to_csv(output_path, index=False)
    print(f"Feature engineered data saved to {output_path}")
    return features_df