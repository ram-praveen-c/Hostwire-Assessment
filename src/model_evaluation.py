import pandas as pd
import json
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt

def evaluate_model(model, X_test, y_test, metrics_path, prediction_vs_actual_path, plot_path):
    """
    Evaluates the trained model and saves metrics and plots.
    """
    predictions = model.predict(X_test)
    
    # Calculate metrics
    mse = mean_squared_error(y_test, predictions)
    rmse = mse ** 0.5
    r2 = r2_score(y_test, predictions)
    
    metrics = {
        'mean_squared_error': mse,
        'root_mean_squared_error': rmse,
        'r2_score': r2
    }
    
    # Save metrics
    with open(metrics_path, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(f"Model metrics saved to {metrics_path}")
    
    # Save predictions vs actual
    results_df = pd.DataFrame({'Actual': y_test, 'Predicted': predictions})
    results_df.to_csv(prediction_vs_actual_path, index=False)
    
    # Plot predictions vs actual
    plt.figure(figsize=(8, 8))
    plt.scatter(y_test, predictions, alpha=0.7, edgecolors='k')
    plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], '--r', linewidth=2, label="Perfect Prediction")
    plt.xlabel('Actual Final Grade')
    plt.ylabel('Predicted Final Grade')
    plt.title('Prediction Accuracy: Actual vs. Predicted')
    plt.grid(True)
    plt.legend()
    plt.savefig(plot_path)
    plt.close()
    print(f"Prediction accuracy plot saved to {plot_path}")