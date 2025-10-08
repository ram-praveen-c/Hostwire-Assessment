def apply_extra_credit(df_adjusted):
    """
    Calculates total extra credit points, capping each at its max value (e.g., 10).
    """
    df_adj = df_adjusted.copy()
    ec_cols = [col for col in df_adj.columns if 'ExtraCredit' in col]
    
    # Cap each extra credit score (e.g., ExtraCredit2 15/10 becomes 10)
    for col in ec_cols:
        max_score = 10 # Assuming all extra credit max scores are 10
        df_adj[col] = df_adj[col].clip(0, max_score)
        
    df_adj['total_extra_credit'] = df_adj[ec_cols].sum(axis=1)
    
    print("Applied extra credit.")
    return df_adj