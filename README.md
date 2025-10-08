# Student Grades Analysis Project

## Overview

This project provides a complete pipeline for analyzing student grades from a raw CSV file. It handles various data quality issues, applies complex grading policies such as late penalties and extra credit, calculates final curved grades, and generates comprehensive reports and visualizations.

## Methodology

The analysis follows these steps:
1.  **Data Cleaning**: Loads the raw data, removes duplicate submissions, and handles missing scores by treating them as zero.
2.  **Late Penalties**: Applies a 10% penalty per day for late homework submissions.
3.  **Makeup Exams**: Replaces absent midterm scores with makeup exam scores.
4.  **Drop Lowest Score**: Drops the lowest of the two homework scores for each student.
5.  **Extra Credit**: Adds capped extra credit points to the total score.
6.  **Final Calculation**: Calculates a final percentage based on the best homework and the midterm.
7.  **Grade Curving**: Applies a curve by shifting all grades up so the top-scoring student receives 100%.
8.  **Reporting**: Generates a detailed final grade report, a class statistics summary, and a grade distribution plot.

## Project Structure

SmartStudentGradeSystem/
├── data/
│   ├── raw_grades.csv                 # Input dataset
│   ├── cleaned_grades.csv             # Processed data
│   └── sample_output.xlsx             # Example report
│
├── src/
│   ├── data_preprocessing.py          # Data cleaning & validation
│   ├── grade_adjustment.py            # Late penalties, extra credit, curve logic
│   ├── model_training.py              # ML model (regression/classification)
│   ├── visualization.py               # Charts & plots
│   ├── report_generator.py            # PDF/Excel report generation
│   └── utils.py                       # Helper functions
│
├── models/
│   └── final_grade_model.pkl          # Trained ML model
│
│
├── app/
│   └── streamlit_app.py               # Interactive dashboard
│
├── reports/
│   └── student_grade_report.pdf       # Final report output
│
├── requirements.txt                   # Python dependencies
├── README.md                          # Project documentation
└── .gitignore                         # Git ignore file
