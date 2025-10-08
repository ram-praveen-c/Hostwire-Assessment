def apply_grade_curve(df_finalized):
    """
    Applies a 'shift' curve: adds the difference between the highest score and 100
    to all students' final grades.
    """
    df_curved = df_finalized.copy()
    
    # Calculate pre-curve final grade
    # Assuming total possible points are 200 (100 for best HW, 100 for Midterm)
    df_curved['final_score_pre_curve'] = (
        (df_curved['total_homework_score'] + df_curved['Midterm']) / 200 * 100
    )
    df_curved['final_score_pre_curve'] += df_curved['total_extra_credit']
    df_curved['final_score_pre_curve'] = df_curved['final_score_pre_curve'].clip(0, 100)

    # Apply curve
    highest_score = df_curved['final_score_pre_curve'].max()
    if highest_score < 100:
        curve_adjustment = 100 - highest_score
        df_curved['curved_final_grade'] = (df_curved['final_score_pre_curve'] + curve_adjustment).clip(0, 100)
    else:
        df_curved['curved_final_grade'] = df_curved['final_score_pre_curve']
    
    print("Applied grade curve.")
    return df_curved