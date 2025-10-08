import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import joblib
import matplotlib.pyplot as plt

def train_model(features_path, model_path, train_path, test_path, feature_importance_plot_path):
    """
    Trains a RandomForestRegressor model to predict final grades.
    - Splits data into training and testing sets
    - Trains the model
    - Saves the model and a feature importance plot
    """
    df = pd.read_csv(features_path)
    
    X = df.drop(['student_id', 'final_grade_target'], axis=1)
    y = df['final_grade_target']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Save splits
    pd.concat([X_train, y_train], axis=1).to_csv(train_path, index=False)
    pd.concat([X_test, y_test], axis=1).to_csv(test_path, index=False)
    
    # Train model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # Save model
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")
    
    # Feature importance
    feature_importances = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
    
    plt.figure(figsize=(10, 6))
    feature_importances.plot(kind='barh')
    plt.title('Feature Importance for Grade Prediction')
    plt.xlabel('Importance')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(feature_importance_plot_path)
    plt.close()
    print(f"Feature importance plot saved to {feature_importance_plot_path}")
    
    return model, X_test, y_test