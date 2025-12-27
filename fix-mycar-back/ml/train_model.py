"""
Car Diagnosis ML Model Training Script
Trains multiple models to predict car problems from symptoms
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.multioutput import MultiOutputClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
import json

# Paths
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'car_diagnosis_dataset.csv')
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')


def load_data():
    """Load and preprocess the dataset."""
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    print(f"Loaded {len(df)} records")
    return df


def prepare_features(df):
    """Prepare features and labels for training."""
    print("Preparing features...")
    
    # Text vectorizer for symptoms
    vectorizer = TfidfVectorizer(
        max_features=500,
        ngram_range=(1, 3),
        stop_words='english'
    )
    
    X = vectorizer.fit_transform(df['symptom'])
    
    # Encode labels
    label_encoders = {}
    y_columns = ['category', 'diagnosis', 'part_involved', 'severity', 'urgency']
    y_encoded = {}
    
    for col in y_columns:
        le = LabelEncoder()
        y_encoded[col] = le.fit_transform(df[col])
        label_encoders[col] = le
    
    # Create y matrix
    y = np.column_stack([y_encoded[col] for col in y_columns])
    
    return X, y, vectorizer, label_encoders, y_columns


def train_models(X, y, y_columns):
    """Train the classification models."""
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    print("Training Random Forest model...")
    rf_model = MultiOutputClassifier(
        RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    )
    rf_model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = rf_model.predict(X_test)
    
    print("\n=== Model Evaluation ===")
    for i, col in enumerate(y_columns):
        acc = accuracy_score(y_test[:, i], y_pred[:, i])
        print(f"{col}: Accuracy = {acc:.4f}")
    
    return rf_model, X_test, y_test


def save_models(vectorizer, model, label_encoders, y_columns, df):
    """Save trained models and encoders."""
    os.makedirs(MODEL_DIR, exist_ok=True)
    
    print("\nSaving models...")
    joblib.dump(vectorizer, os.path.join(MODEL_DIR, 'vectorizer.pkl'))
    joblib.dump(model, os.path.join(MODEL_DIR, 'diagnosis_model.pkl'))
    joblib.dump(label_encoders, os.path.join(MODEL_DIR, 'label_encoders.pkl'))
    
    # Save metadata
    metadata = {
        'y_columns': y_columns,
        'categories': df['category'].unique().tolist(),
        'severities': df['severity'].unique().tolist(),
        'urgencies': df['urgency'].unique().tolist()
    }
    
    with open(os.path.join(MODEL_DIR, 'metadata.json'), 'w') as f:
        json.dump(metadata, f, indent=2)
    
    # Save cost mapping
    cost_mapping = df.groupby('diagnosis').agg({
        'estimated_cost_min': 'mean',
        'estimated_cost_max': 'mean',
        'repair_action': 'first'
    }).to_dict('index')
    
    with open(os.path.join(MODEL_DIR, 'cost_mapping.json'), 'w') as f:
        json.dump(cost_mapping, f, indent=2)
    
    print(f"Models saved to {MODEL_DIR}")


def main():
    """Main training pipeline."""
    print("=" * 50)
    print("Car Diagnosis ML Model Training")
    print("=" * 50)
    
    # Load data
    df = load_data()
    
    # Prepare features
    X, y, vectorizer, label_encoders, y_columns = prepare_features(df)
    
    # Train models
    model, X_test, y_test = train_models(X, y, y_columns)
    
    # Save models
    save_models(vectorizer, model, label_encoders, y_columns, df)
    
    print("\n" + "=" * 50)
    print("Training completed successfully!")
    print("=" * 50)


if __name__ == '__main__':
    main()

