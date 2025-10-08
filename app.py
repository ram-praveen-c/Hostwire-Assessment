import streamlit as st
import pandas as pd
import os
import joblib
from PIL import Image
import plotly.express as px

# --- Page Configuration ---
st.set_page_config(
    page_title="Student Grade Analysis Dashboard",
    page_icon="🎓",
    layout="wide"
)

# --- Caching Data Loading ---
@st.cache_data
def load_data():
    """Loads all the final data artifacts from the pipeline run."""
    # Official data (imputed)
    imputed_grades = pd.read_csv('outputs/student_final_grades_report.csv')
    excel_breakdown = pd.read_excel('outputs/student_grade_breakdown.xlsx')
    
    # Comparison data (dropped rows)
    if os.path.exists('analytics/final_grades_dropped_rows.csv'):
        dropped_grades = pd.read_csv('analytics/final_grades_dropped_rows.csv')
    else:
        dropped_grades = None

    # Load model
    model = joblib.load('models/grade_prediction_model.pkl')
    
    return imputed_grades, excel_breakdown, dropped_grades, model

# --- Load All Data ---
imputed_df, breakdown_df, dropped_df, model = load_data()

# --- Sidebar Navigation ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", [
    "Dashboard Summary", 
    "Missing Data Handling", # <-- New Page
    "Detailed Grade Breakdown", 
    "Grade Prediction Tool"
])
st.sidebar.markdown("---")
st.sidebar.info("This dashboard presents an analysis of student grades and includes a predictive model for student performance.")

# ======================================================================================
# --- Page 1: Dashboard Summary ---
# ======================================================================================
if page == "Dashboard Summary":
    st.title("📊 Dashboard Summary (Based on Imputed Data)")
    st.markdown("An overview of class performance and predictive model insights based on the official grading policy where missing scores are treated as zero.")

    # --- Key Metrics ---
    avg_grade = imputed_df['curved_final_grade'].mean()
    median_grade = imputed_df['curved_final_grade'].median()
    num_students = len(imputed_df)
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students Analyzed", num_students)
    col2.metric("Class Average", f"{avg_grade:.2f}%")
    col3.metric("Median Grade", f"{median_grade:.2f}%")
    
    st.markdown("---")

    # --- Visualizations ---
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Final Grade Distribution")
        grade_dist_img = Image.open('outputs/visualizations/grade_distribution_chart.png')
        st.image(grade_dist_img, use_column_width=True)

    with col2:
        st.subheader("Impact of Grade Curve")
        curve_img = Image.open('outputs/visualizations/curve_comparison_chart.png')
        st.image(curve_img, use_column_width=True)

    st.subheader("Predictive Model Insights")
    col1, col2 = st.columns(2)
    with col1:
        st.write("#### Feature Importance")
        st.write("Which factors were most predictive of a student's final grade?")
        feature_img = Image.open('models/feature_importance_plot.png')
        st.image(feature_img, use_column_width=True)
    with col2:
        st.write("#### Prediction Accuracy")
        st.write("How well did the model's predictions match the actual results?")
        accuracy_img = Image.open('outputs/visualizations/prediction_accuracy_chart.png')
        st.image(accuracy_img, use_column_width=True)

# ======================================================================================
# --- Page 2: Missing Data Handling Comparison ---
# ======================================================================================
elif page == "Missing Data Handling":
    st.title("🔍 Missing Data Handling Comparison")
    st.markdown("""
    This page compares the impact of two common strategies for handling missing scores. 
    Understanding this is crucial as it can affect overall class statistics and individual student outcomes.
    """)
    st.markdown("---")

    if dropped_df is None:
        st.error("Comparison data not found. Please run the `main.py` pipeline to generate the necessary files.")
    else:
        col1, col2 = st.columns(2)

        # --- Column 1: Impute Strategy ---
        with col1:
            st.header("Strategy 1: Impute with Zero")
            st.info("Missing scores are replaced with a value of 0. This assumes a missing assignment is a failed assignment.")
            
            # Metrics
            st.subheader("Key Metrics")
            num_students_impute = len(imputed_df)
            avg_grade_impute = imputed_df['curved_final_grade'].mean()
            median_grade_impute = imputed_df['curved_final_grade'].median()
            
            st.metric("Number of Students Analyzed", f"{num_students_impute}")
            st.metric("Final Class Average", f"{avg_grade_impute:.2f}%")
            st.metric("Final Median Grade", f"{median_grade_impute:.2f}%")
            
            # Grade Distribution Plot
            st.subheader("Grade Distribution")
            fig_impute = px.bar(
                imputed_df['letter_grade'].value_counts().sort_index(),
                title="Distribution (Impute Strategy)",
                labels={'index': 'Letter Grade', 'value': 'Count'},
                color_discrete_sequence=px.colors.sequential.Viridis
            )
            st.plotly_chart(fig_impute, use_container_width=True)

        # --- Column 2: Drop Strategy ---
        with col2:
            st.header("Strategy 2: Drop Students")
            st.warning("Any student with at least one missing score is completely removed from the dataset.")

            # Metrics
            st.subheader("Key Metrics")
            num_students_dropped = len(dropped_df)
            avg_grade_dropped = dropped_df['curved_final_grade'].mean()
            median_grade_dropped = dropped_df['curved_final_grade'].median()

            st.metric("Number of Students Analyzed", f"{num_students_dropped}", delta=f"{num_students_dropped - num_students_impute} students", delta_color="inverse")
            st.metric("Final Class Average", f"{avg_grade_dropped:.2f}%", delta=f"{avg_grade_dropped - avg_grade_impute:.2f}%")
            st.metric("Final Median Grade", f"{median_grade_dropped:.2f}%", delta=f"{median_grade_dropped - median_grade_impute:.2f}%")

            # Grade Distribution Plot
            st.subheader("Grade Distribution")
            fig_dropped = px.bar(
                dropped_df['letter_grade'].value_counts().sort_index(),
                title="Distribution (Drop Strategy)",
                labels={'index': 'Letter Grade', 'value': 'Count'},
                color_discrete_sequence=px.colors.sequential.Plasma
            )
            st.plotly_chart(fig_dropped, use_container_width=True)

        # --- Conclusion Section ---
        st.markdown("---")
        st.header("Conclusion & Trade-Offs")
        st.markdown("""
        *   **Imputing with Zero** is often standard for grading as it preserves the entire student roster but can significantly **lower the class average**, especially if many assignments are missing. It gives a realistic view of the entire class's performance.
        *   **Dropping Students** results in a "cleaner" dataset for statistical analysis and often **raises the class average**, as it typically removes lower-performing or less engaged students. However, this method **reduces the sample size** and can paint an overly optimistic picture of class performance by ignoring students who may be struggling.
        """)

# ======================================================================================
# --- Page 3: Detailed Grade Breakdown ---
# ======================================================================================
elif page == "Detailed Grade Breakdown":
    st.title("📑 Detailed Grade Breakdown")
    st.markdown("Explore the full grade sheet with all calculated adjustments (based on the official 'Impute with Zero' policy).")
    
    # Display the detailed dataframe from the Excel file
    st.dataframe(breakdown_df)
    
    # Allow filtering by student
    student_list = ["All"] + breakdown_df['student_id'].tolist()
    selected_student = st.selectbox("Select a Student to Highlight", student_list)
    
    if selected_student != "All":
        st.write(f"#### Data for {selected_student}")
        highlighted_df = breakdown_df[breakdown_df['student_id'] == selected_student]
        st.dataframe(highlighted_df)
    
# ======================================================================================
# --- Page 4: Grade Prediction Tool ---
# ======================================================================================
elif page == "Grade Prediction Tool":
    st.title("🔮 Grade Prediction Tool")
    st.markdown("Use the trained model to predict a student's final grade based on their performance.")

    st.write("Enter the student's performance metrics:")
    
    col1, col2 = st.columns(2)
    with col1:
        # Input fields for features
        avg_hw = st.slider("Average Homework Score (%)", 0.0, 100.0, 85.0)
        midterm = st.slider("Midterm Score (%)", 0.0, 100.0, 75.0)
    with col2:
        lateness = st.number_input("Number of Late Assignments", min_value=0, max_value=10, value=1)
        missing = st.number_input("Number of Missing Assignments", min_value=0, max_value=10, value=0)

    # Prediction button
    if st.button("Predict Final Grade"):
        # Create a dataframe for the model
        input_data = pd.DataFrame({
            'avg_homework_score': [avg_hw],
            'midterm_score': [midterm],
            'lateness_frequency': [lateness],
            'missing_assignments': [missing]
        })
        
        # Make prediction
        prediction = model.predict(input_data)[0]
        
        st.success(f"**Predicted Final Grade: {prediction:.2f}%**")
        
        if prediction < 60:
            st.warning("This student may be at risk of failing.")
        elif prediction < 75:
            st.info("This student's performance is average.")
        else:
            st.balloons()
            st.success("This student is on track for a good grade!")