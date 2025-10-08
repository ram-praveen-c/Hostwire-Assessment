import pandas as pd
from src.utils import parse_days_late

def apply_late_penalties(df_wide, df_long_original):
    """
    Applies a 10% penalty per day for late submissions.
    The penalty is based on the max_score of the assignment (assumed to be 100).
    """
    df_adj = df_wide.copy()
    late_submissions = df_long_original[df_long_original['submission_type'] == 'late']
    
    for _, row in late_submissions.iterrows():
        student_id = row['student_id']
        assignment = row['assignment']
        days_late = parse_days_late(row['notes'])
        
        if assignment in df_adj.columns:
            penalty = 0.10 * 100 * days_late
            current_score = df_adj.loc[df_adj['student_id'] == student_id, assignment].values[0]
            adjusted_score = max(0, current_score - penalty)
            df_adj.loc[df_adj['student_id'] == student_id, assignment] = adjusted_score
            
    print("Applied late penalties.")
    return df_adj

