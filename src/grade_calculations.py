import pandas as pd
import numpy as np
from . import utils

def apply_late_penalties(df_wide, df_long):
    """Applies a 10% per day penalty for late submissions."""
    df_adj = df_wide.copy()
    late_submissions = df_long[df_long['submission_type'] == 'late']
    
    for _, row in late_submissions.iterrows():
        student_id, assignment, notes = row['student_id'], row['assignment'], row['notes']
        if assignment in df_adj.columns:
            days_late = utils.parse_days_late(notes)
            penalty = 0.10 * 100 * days_late  # Assumes max score of 100
            current_score = df_adj.loc[df_adj['student_id'] == student_id, assignment].values[0]
            df_adj.loc[df_adj['student_id'] == student_id, assignment] = max(0, current_score - penalty)
            
    return df_adj

def handle_makeup_exams(df_adj):
    """Replaces original midterm scores with makeup scores where applicable."""
    if 'Midterm_Makeup' in df_adj.columns and 'Midterm' in df_adj.columns:
        df_adj['Midterm'] = np.where(
            (df_adj['Midterm'] == 0) & (df_adj['Midterm_Makeup'] > 0),
            df_adj['Midterm_Makeup'],
            df_adj['Midterm']
        )
    return df_adj

def calculate_homework_score(df_adj):
    """Calculates total homework score after dropping the lowest one."""
    homework_cols = [col for col in df_adj.columns if 'Homework' in col]
    df_adj['lowest_homework'] = df_adj[homework_cols].min(axis=1)
    df_adj['total_homework'] = df_adj[homework_cols].sum(axis=1) - df_adj['lowest_homework']
    # Assuming two homeworks, so one is kept. Max score is 100.
    return df_adj

def apply_extra_credit(df_adj):
    """Adds extra credit points, capping each at its maximum."""
    extra_credit_cols = [col for col in df_adj.columns if 'ExtraCredit' in col]
    # Cap each extra credit assignment at 10 points
    for col in extra_credit_cols:
        df_adj[col] = df_adj[col].clip(0, 10)
    df_adj['total_extra_credit'] = df_adj[extra_credit_cols].sum(axis=1)
    return df_adj

def calculate_final_grades(df_processed):
    """Calculates raw and curved final grades."""
    # Total possible points = 100 (from best homework) + 100 (from midterm) = 200
    total_possible_points = 200
    
    # Calculate total points
    df_processed['final_points'] = (
        df_processed['total_homework'] + 
        df_processed['Midterm'] + 
        df_processed['total_extra_credit']
    )
    
    # Calculate percentage, capping at 100%
    df_processed['final_percentage'] = (df_processed['final_points'] / total_possible_points) * 100
    df_processed['final_percentage'] = df_processed['final_percentage'].clip(0, 100)
    
    # Apply curve
    highest_score = df_processed['final_percentage'].max()
    curve_adjustment = 100 - highest_score
    df_processed['curved_grade'] = (df_processed['final_percentage'] + curve_adjustment).clip(0, 100)
    
    # Assign letter grade
    df_processed['letter_grade'] = df_processed['curved_grade'].apply(utils.assign_letter_grade)
    
    return df_processed

def run_all_calculations(df_wide, df_long):
    """Executes the full grade calculation pipeline."""
    df_adj = apply_late_penalties(df_wide, df_long)
    df_adj = handle_makeup_exams(df_adj)
    df_adj = calculate_homework_score(df_adj)
    df_adj = apply_extra_credit(df_adj)
    final_grades_df = calculate_final_grades(df_adj)
    return final_grades_df