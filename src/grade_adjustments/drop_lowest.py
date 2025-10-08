# src/grade_adjustments/drop_lowest.py

def drop_lowest_homework(df_adjusted):  # <-- THIS IS THE FUNCTION DEFINITION
    """
    Identifies and excludes the lowest homework score from the final calculation.
    """
    df_adj = df_adjusted.copy()
    hw_cols = [col for col in df_adj.columns if 'Homework' in col]
    
    if len(hw_cols) > 1:
        df_adj['lowest_homework_score'] = df_adj[hw_cols].min(axis=1)
        df_adj['total_homework_score'] = df_adj[hw_cols].sum(axis=1) - df_adj['lowest_homework_score']
    elif hw_cols:
        df_adj['total_homework_score'] = df_adj[hw_cols[0]]
        
    print("Dropped lowest homework score.")
    return df_adj