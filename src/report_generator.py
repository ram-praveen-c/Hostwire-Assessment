import pandas as pd
from fpdf import FPDF, HTMLMixin
import json
from datetime import datetime
import os

# A custom PDF class to handle headers and footers
class PDF(FPDF, HTMLMixin):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Student Grade Analysis and Performance Prediction', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(5)

    def chapter_body(self, body_text_path):
        # Use utf-8 encoding to prevent potential errors with special characters
        with open(body_text_path, 'r', encoding='utf-8') as f:
            body = f.read()
        
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 5, body)
        self.ln()

    def add_image_section(self, title, image_path):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        if os.path.exists(image_path):
            self.image(image_path, w=170)
        else:
            self.set_font('Arial', 'I', 10)
            self.cell(0, 10, '[Image not found]', 0, 1, 'L')
        self.ln(5)

def generate_excel_report(df_final, output_path):
    """
    Generates a multi-sheet Excel report with a detailed grade breakdown.
    """
    report_cols = [
        'student_id', 'Homework1', 'Homework2', 'Midterm',
        'total_homework_score', 'lowest_homework_score',
        'total_extra_credit', 'final_score_pre_curve',
        'curved_final_grade', 'letter_grade'
    ]
    # Filter for columns that actually exist in the final dataframe
    existing_cols = [col for col in report_cols if col in df_final.columns]
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df_final[existing_cols].to_excel(writer, sheet_name='Final Grade Breakdown', index=False)
    
    print(f"Excel report saved to {output_path}")

def generate_enhanced_pdf_report(analytics, output_path, visualizations_dir, models_dir, docs_dir):
    """
    Generates a comprehensive PDF report including methodology and model design.
    """
    pdf = PDF()
    pdf.add_page()
    
    # --- Title Page ---
    pdf.set_font('Arial', 'B', 24)
    pdf.cell(0, 20, 'Student Grade Analysis Report', 0, 1, 'C')
    pdf.set_font('Arial', 'I', 12)
    pdf.cell(0, 10, f"Report Generated: {datetime.now().strftime('%Y-%m-%d')}", 0, 1, 'C')
    pdf.ln(20)

    # --- Chapter 1: Methodology ---
    pdf.add_page()
    pdf.chapter_title("1. Project Methodology")
    pdf.chapter_body(os.path.join(docs_dir, 'Methodology.md'))

    # --- Chapter 2: Class Statistics Summary ---
    pdf.chapter_title("2. Class Performance Summary")
    stats_before = analytics['before_curve']
    stats_after = analytics['after_curve']
    
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 8, "Performance Before Grade Curve:", ln=True)
    pdf.set_font('Arial', '', 10)
    # THIS IS THE CORRECTED LINE
    pdf.multi_cell(0, 5, f"  - Average Grade: {stats_before['mean']:.2f}%\n  - Standard Deviation: {stats_before['std']:.2f}\n  - Median Grade: {stats_before['50%']:.2f}%")
    pdf.ln(5)
    
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 8, "Performance After Grade Curve:", ln=True)
    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 5, f"  - Average Grade: {stats_after['mean']:.2f}%\n  - Standard Deviation: {stats_after['std']:.2f}\n  - Highest Grade: {stats_after['max']:.2f}%")
    pdf.ln(5)

    pdf.add_image_section("Grade Distribution (Final)", os.path.join(visualizations_dir, 'grade_distribution_chart.png'))
    pdf.add_image_section("Impact of Grade Curve", os.path.join(visualizations_dir, 'curve_comparison_chart.png'))

    # --- Chapter 3: Predictive Model Design & Evaluation ---
    pdf.add_page()
    pdf.chapter_title("3. Predictive Model Design")
    pdf.chapter_body(os.path.join(docs_dir, 'Model_Design.md'))
    
    pdf.chapter_title("4. Model Evaluation")
    # Load metrics from JSON
    with open(os.path.join(models_dir, 'model_metrics.json'), 'r') as f:
        metrics = json.load(f)
    
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(0, 8, "Key Performance Metrics:", ln=True)
    pdf.set_font('Arial', '', 10)
    pdf.multi_cell(0, 5, f"  - Root Mean Squared Error (RMSE): {metrics['root_mean_squared_error']:.2f} grade points\n  - R-squared (R²): {metrics['r2_score']:.2f}")
    pdf.ln(5)
    pdf.chapter_body(os.path.join(docs_dir, 'Evaluation_Report.md'))

    pdf.add_image_section("Predictive Feature Importance", os.path.join(models_dir, 'feature_importance_plot.png'))
    pdf.add_image_section("Prediction Accuracy (Actual vs. Predicted)", os.path.join(visualizations_dir, 'prediction_accuracy_chart.png'))

    pdf.output(output_path)
    print(f"Enhanced PDF report saved to {output_path}")