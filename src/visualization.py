import matplotlib.pyplot as plt
import seaborn as sns

def generate_visualizations(df_final, output_dir):
    """
    Generates and saves all required visualizations.
    """
    # 1. Grade Distribution Chart (CORRECTED LINE)
    plt.figure(figsize=(10, 6))
    sns.countplot(data=df_final, x='letter_grade', hue='letter_grade', order=['A', 'B', 'C', 'D', 'F'], palette='viridis', legend=False)
    plt.title('Final Letter Grade Distribution')
    plt.xlabel('Letter Grade')
    plt.ylabel('Number of Students')
    plt.savefig(f"{output_dir}/grade_distribution_chart.png")
    plt.close()
    
    # 2. Curve Comparison Chart
    plt.figure(figsize=(10, 6))
    sns.kdeplot(df_final['final_score_pre_curve'], label='Before Curve', fill=True, alpha=0.5)
    sns.kdeplot(df_final['curved_final_grade'], label='After Curve', fill=True, alpha=0.5)
    plt.title('Grade Distribution Before and After Curve')
    plt.xlabel('Final Score (%)')
    plt.ylabel('Density')
    plt.legend()
    plt.savefig(f"{output_dir}/curve_comparison_chart.png")
    plt.close()

    # 3. Feature Correlation Heatmap
    corr_cols = ['avg_homework_score', 'midterm_score', 'lateness_frequency', 'missing_assignments', 'final_grade_target']
    existing_cols = [col for col in corr_cols if col in df_final.columns]
    if len(existing_cols) > 1:
        plt.figure(figsize=(10, 8))
        correlation_matrix = df_final[existing_cols].corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt='.2f')
        plt.title('Feature Correlation Heatmap')
        plt.savefig(f"{output_dir}/feature_correlation_heatmap.png")
        plt.close()
    
    print(f"All visualizations saved to {output_dir}")