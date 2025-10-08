import os
import pandas as pd
from src import data_cleaning, feature_engineering, model_training, model_evaluation, visualization, report_generator
from src.grade_adjustments import late_penalties, makeup_exams, extra_credit, drop_lowest, grade_curve
from src.utils import assign_letter_grade

# --- Define Paths ---
# Input
DATA_DIR = 'data'
RAW_GRADES_PATH = os.path.join(DATA_DIR, 'student_grades_raw.csv')

# Processed Data
CLEANED_DATA_PATH = os.path.join(DATA_DIR, 'student_grades_cleaned.csv')
FEATURE_DATA_PATH = os.path.join(DATA_DIR, 'student_grades_with_features.csv')
TRAIN_TEST_DIR = os.path.join(DATA_DIR, 'train_test_split')
TRAIN_PATH = os.path.join(TRAIN_TEST_DIR, 'train.csv')
TEST_PATH = os.path.join(TRAIN_TEST_DIR, 'test.csv')

# Model Artifacts
MODELS_DIR = 'models'
MODEL_PATH = os.path.join(MODELS_DIR, 'grade_prediction_model.pkl')
METRICS_PATH = os.path.join(MODELS_DIR, 'model_metrics.json')
FEATURE_IMPORTANCE_PLOT_PATH = os.path.join(MODELS_DIR, 'feature_importance_plot.png')

# Analytics & Outputs
ANALYTICS_DIR = 'analytics'
OUTPUTS_DIR = 'outputs'
VISUALIZATIONS_DIR = os.path.join(OUTPUTS_DIR, 'visualizations')
EXCEL_REPORT_PATH = os.path.join(OUTPUTS_DIR, 'student_grade_breakdown.xlsx')
PDF_REPORT_PATH = os.path.join(OUTPUTS_DIR, 'Final_Report.pdf')
PREDICTION_PLOT_PATH = os.path.join(VISUALIZATIONS_DIR, 'prediction_accuracy_chart.png')
PREDICTION_VS_ACTUAL_PATH = os.path.join(ANALYTICS_DIR, 'prediction_vs_actual.csv')

# New path for the comparison file
GRADES_DROPPED_ROWS_PATH = os.path.join(ANALYTICS_DIR, 'final_grades_dropped_rows.csv')


def run_grade_adjustment_pipeline(df_wide, df_long):
    """A helper function to run the full grade adjustment process."""
    df_adj = late_penalties.apply_late_penalties(df_wide, df_long)
    df_adj = makeup_exams.handle_makeup_exams(df_adj)
    df_adj = extra_credit.apply_extra_credit(df_adj)
    df_adj = drop_lowest.drop_lowest_homework(df_adj)
    df_final = grade_curve.apply_grade_curve(df_adj)
    df_final['letter_grade'] = df_final['curved_final_grade'].apply(assign_letter_grade)
    return df_final

def main():
    """Main function to run the entire data analysis and modeling pipeline."""
    
    # --- Create Directories ---
    os.makedirs(TRAIN_TEST_DIR, exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(ANALYTICS_DIR, exist_ok=True)
    os.makedirs(VISUALIZATIONS_DIR, exist_ok=True)
    
    # --- Part 1A: Grade Calculation Pipeline (Official Run with IMPUTE strategy) ---
    print("--- Starting Grade Calculation Pipeline (Strategy: Impute Missing Values) ---")
    
    # 1. Clean and Prepare Data using the default 'impute' strategy
    df_wide_imputed, df_long_imputed = data_cleaning.clean_and_prepare_data(
        RAW_GRADES_PATH, CLEANED_DATA_PATH, missing_value_strategy='impute'
    )
    
    # 2. Run all adjustments for the official report
    df_final_imputed = run_grade_adjustment_pipeline(df_wide_imputed, df_long_imputed)

    # 3. Generate Official Analytics Data
    analytics_data = {
        'before_curve': df_final_imputed['final_score_pre_curve'].describe(),
        'after_curve': df_final_imputed['curved_final_grade'].describe(),
        'grade_dist': df_final_imputed['letter_grade'].value_counts().to_frame()
    }

    # --- Part 1B: Generate Comparison Data (DROP strategy) ---
    print("\n--- Generating Comparison Data (Strategy: Drop Missing Values) ---")
    df_wide_dropped, df_long_dropped = data_cleaning.clean_and_prepare_data(
        RAW_GRADES_PATH, 
        os.path.join(DATA_DIR, 'student_grades_cleaned_dropped.csv'), # A temp file
        missing_value_strategy='drop'
    )
    df_final_dropped = run_grade_adjustment_pipeline(df_wide_dropped, df_long_dropped)
    # Save this result for the Streamlit app to use
    df_final_dropped.to_csv(GRADES_DROPPED_ROWS_PATH, index=False)


    # --- Part 2: Reporting Pipeline (Based on Official Imputed Data) ---
    print("\n--- Starting Reporting Pipeline ---")
    
    # Generate the essential CSV and Excel files needed for the Streamlit app and records
    df_final_imputed[['student_id', 'curved_final_grade', 'letter_grade']].to_csv(
        os.path.join(OUTPUTS_DIR, 'student_final_grades_report.csv'), index=False
    )
    report_generator.generate_excel_report(df_final_imputed, EXCEL_REPORT_PATH)
    analytics_data['before_curve'].to_csv(f"{ANALYTICS_DIR}/class_statistics_before_curve.csv")
    analytics_data['after_curve'].to_csv(f"{ANALYTICS_DIR}/class_statistics_after_curve.csv")
    analytics_data['grade_dist'].to_csv(f"{ANALYTICS_DIR}/grade_distribution.csv")
    print("CSV and Excel reports generated.")


    # --- Part 3: Machine Learning Pipeline (Based on Official Imputed Data) ---
    print("\n--- Starting Machine Learning Pipeline ---")
    
    # 1. Feature Engineering
    features_df = feature_engineering.create_features(df_final_imputed, df_long_imputed, FEATURE_DATA_PATH)
    
    # 2. Model Training
    model, X_test, y_test = model_training.train_model(
        FEATURE_DATA_PATH, MODEL_PATH, TRAIN_PATH, TEST_PATH, FEATURE_IMPORTANCE_PLOT_PATH
    )
    
    # 3. Model Evaluation
    model_evaluation.evaluate_model(
        model, X_test, y_test, METRICS_PATH, PREDICTION_VS_ACTUAL_PATH, PREDICTION_PLOT_PATH
    )
    
    # --- Part 4: Final Visualizations & PDF Report ---
    print("\n--- Generating Final Visualizations and Enhanced PDF ---")
    
    DOCS_DIR = 'docs' # Define the docs directory
    
    # Add features to df_final for the correlation heatmap
    df_final_for_viz = df_final_imputed.merge(features_df, on='student_id', how='left')
    
    # Generate the plots
    visualization.generate_visualizations(df_final_for_viz, VISUALIZATIONS_DIR)
    
    # Call the new, enhanced PDF generator function
    report_generator.generate_enhanced_pdf_report(
        analytics_data, 
        PDF_REPORT_PATH, 
        VISUALIZATIONS_DIR, 
        MODELS_DIR, 
        DOCS_DIR
    )
    
    print("\n--- Pipeline Finished Successfully! ---")

if __name__ == '__main__':
    main()