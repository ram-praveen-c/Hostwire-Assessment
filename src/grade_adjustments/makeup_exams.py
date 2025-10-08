import numpy as np

def handle_makeup_exams(df_adjusted):
    """
    Replaces original Midterm score with Midterm_Makeup score if the original was 0.
    """
    df_adj = df_adjusted.copy()
    if 'Midterm' in df_adj.columns and 'Midterm_Makeup' in df_adj.columns:
        df_adj['Midterm'] = np.where(
            (df_adj['Midterm'] == 0) & (df_adj['Midterm_Makeup'] > 0),
            df_adj['Midterm_Makeup'],
            df_adj['Midterm']
        )
    print("Handled makeup exams.")
    return df_adj