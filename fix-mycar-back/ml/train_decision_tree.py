"""
Car Diagnosis Decision Tree Model Training Script
Trains a Decision Tree model using the automotive faults JSON dataset
"""

import pandas as pd
import numpy as np
import json
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.tree import DecisionTreeClassifier
from sklearn.multioutput import MultiOutputClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
import joblib

# Paths
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'automotive_faults_aktc_obike_et_al.json')
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')


def load_json_data():
    """Load and preprocess the JSON dataset."""
    print("Loading JSON dataset...")
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} records")
    return data


def convert_to_dataframe(data):
    """Convert JSON data to pandas DataFrame for training."""
    print("Converting JSON to DataFrame...")
    
    records = []
    for entry in data:
        # Combine symptoms into a single text string
        symptoms_text = " ".join(entry.get('symptoms', []))
        
        # Extract diagnosis steps for additional context
        diagnosis_steps_text = ""
        if 'diagnosis_steps' in entry:
            steps = []
            for step_obj in entry['diagnosis_steps']:
                step_text = step_obj.get('step', '')
                results = step_obj.get('result', [])
                steps.append(f"{step_text} {' '.join(results)}")
            diagnosis_steps_text = " ".join(steps)
        
        # Combine all text features
        combined_text = f"{symptoms_text} {diagnosis_steps_text}".strip()
        
        # Determine severity based on category (you can customize this)
        category = entry.get('category', 'Unknown')
        severity = determine_severity(category)
        
        # Determine urgency based on category
        urgency = determine_urgency(category)
        
        # Determine part involved (use subcategory)
        part_involved = entry.get('subcategory', 'Unknown')
        
        # Create diagnosis label (category + subcategory)
        diagnosis = f"{category} - {part_involved}"
        
        records.append({
            'symptom': combined_text,
            'symptoms_list': symptoms_text,
            'category': category,
            'subcategory': part_involved,
            'diagnosis': diagnosis,
            'part_involved': part_involved,
            'severity': severity,
            'urgency': urgency,
            'estimated_cost_min': estimate_cost_min(category, part_involved),
            'estimated_cost_max': estimate_cost_max(category, part_involved),
            'repair_action': generate_repair_action(category, part_involved)
        })
    
    df = pd.DataFrame(records)
    print(f"Created DataFrame with {len(df)} records")
    print(f"Categories: {df['category'].nunique()}")
    print(f"Subcategories: {df['subcategory'].nunique()}")
    
    return df


def determine_severity(category):
    """Determine severity level based on category."""
    critical_categories = ['Brake System', 'ABS System', 'Steering System', 'Suspension System']
    severe_categories = ['Engine System', 'Transmission System', 'Electrical System']
    moderate_categories = ['Cooling System', 'Fuel System', 'Exhaust System']
    
    if any(cat in category for cat in critical_categories):
        return 'critical'
    elif any(cat in category for cat in severe_categories):
        return 'severe'
    elif any(cat in category for cat in moderate_categories):
        return 'moderate'
    else:
        return 'minor'


def determine_urgency(category):
    """Determine urgency level based on category."""
    critical_categories = ['Brake System', 'ABS System', 'Steering System']
    high_categories = ['Engine System', 'Transmission System', 'Suspension System']
    medium_categories = ['Electrical System', 'Cooling System', 'Fuel System']
    
    if any(cat in category for cat in critical_categories):
        return 'critical'
    elif any(cat in category for cat in high_categories):
        return 'high'
    elif any(cat in category for cat in medium_categories):
        return 'medium'
    else:
        return 'low'


def estimate_cost_min(category, part_involved):
    """Estimate minimum repair cost."""
    base_costs = {
        'ABS System': 150,
        'Brake System': 100,
        'Engine System': 300,
        'Transmission System': 400,
        'Cooling System': 80,
        'Fuel System': 120,
        'Electrical System': 100,
        'Air Conditioning System': 150,
        'Steering System': 200,
        'Suspension System': 150,
        'Exhaust System': 100
    }
    
    cost = base_costs.get(category, 100)
    
    # Adjust based on part complexity
    if 'Module' in part_involved or 'Control' in part_involved:
        cost += 50
    if 'Compressor' in part_involved or 'Turbo' in part_involved:
        cost += 100
    
    return cost


def estimate_cost_max(category, part_involved):
    """Estimate maximum repair cost."""
    min_cost = estimate_cost_min(category, part_involved)
    return int(min_cost * 2.5)  # Max is typically 2.5x min


def generate_repair_action(category, part_involved):
    """Generate repair action description."""
    actions = {
        'ABS System': f'Inspect and repair {part_involved}. Check wiring and connections.',
        'Brake System': f'Replace or repair {part_involved}. Ensure proper brake function.',
        'Engine System': f'Diagnose and repair {part_involved}. Check for leaks and proper operation.',
        'Transmission System': f'Service or replace {part_involved}. Check fluid levels.',
        'Cooling System': f'Repair or replace {part_involved}. Check coolant levels and leaks.',
        'Fuel System': f'Inspect and repair {part_involved}. Check fuel pressure and filters.',
        'Electrical System': f'Diagnose and repair {part_involved}. Check connections and fuses.',
        'Air Conditioning System': f'Service or replace {part_involved}. Check refrigerant levels.',
        'Steering System': f'Inspect and repair {part_involved}. Check alignment and fluid.',
        'Suspension System': f'Replace or repair {part_involved}. Check for wear and damage.',
        'Exhaust System': f'Repair or replace {part_involved}. Check for leaks and damage.'
    }
    
    return actions.get(category, f'Inspect and repair {part_involved}. Consult a mechanic for detailed diagnosis.')


def prepare_features(df):
    """Prepare features and labels for training."""
    print("Preparing features...")
    
    # Text vectorizer for symptoms
    vectorizer = TfidfVectorizer(
        max_features=1000,
        ngram_range=(1, 2),
        stop_words='english',
        min_df=2,
        max_df=0.95
    )
    
    # Use symptom text for features
    X = vectorizer.fit_transform(df['symptom'])
    
    print(f"Feature matrix shape: {X.shape}")
    
    # Encode labels
    label_encoders = {}
    y_columns = ['category', 'diagnosis', 'part_involved', 'severity', 'urgency']
    y_encoded = {}
    
    for col in y_columns:
        le = LabelEncoder()
        y_encoded[col] = le.fit_transform(df[col])
        label_encoders[col] = le
        print(f"{col}: {len(le.classes_)} unique values")
    
    # Create y matrix
    y = np.column_stack([y_encoded[col] for col in y_columns])
    
    return X, y, vectorizer, label_encoders, y_columns


def train_decision_tree(X, y, y_columns):
    """Train Decision Tree model."""
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=None
    )
    
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    print("\nTraining Decision Tree model...")
    # Use Decision Tree with optimized parameters for small datasets
    # Reduced max_depth to prevent overfitting on small dataset
    dt_model = MultiOutputClassifier(
        DecisionTreeClassifier(
            max_depth=10,
            min_samples_split=3,
            min_samples_leaf=1,
            random_state=42,
            criterion='gini',
            class_weight='balanced'  # Handle class imbalance
        )
    )
    
    dt_model.fit(X_train, y_train)
    
    # Evaluate
    print("\nEvaluating model...")
    y_pred = dt_model.predict(X_test)
    
    print("\n=== Model Evaluation ===")
    for i, col in enumerate(y_columns):
        acc = accuracy_score(y_test[:, i], y_pred[:, i])
        print(f"{col}: Accuracy = {acc:.4f}")
    
    # Detailed classification report for main diagnosis
    diagnosis_idx = y_columns.index('diagnosis')
    print(f"\n=== Detailed Report for Diagnosis ===")
    unique_classes = np.unique(np.concatenate([y_test[:, diagnosis_idx], y_pred[:, diagnosis_idx]]))
    print(classification_report(
        y_test[:, diagnosis_idx],
        y_pred[:, diagnosis_idx],
        labels=unique_classes,
        target_names=[f'Class_{i}' for i in unique_classes],
        zero_division=0
    ))
    
    return dt_model, X_test, y_test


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
        'categories': sorted(df['category'].unique().tolist()),
        'subcategories': sorted(df['subcategory'].unique().tolist()),
        'severities': sorted(df['severity'].unique().tolist()),
        'urgencies': sorted(df['urgency'].unique().tolist()),
        'model_type': 'DecisionTree',
        'total_samples': len(df)
    }
    
    with open(os.path.join(MODEL_DIR, 'metadata.json'), 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    # Save cost mapping
    cost_mapping = {}
    for _, row in df.iterrows():
        diagnosis = row['diagnosis']
        if diagnosis not in cost_mapping:
            cost_mapping[diagnosis] = {
                'estimated_cost_min': float(row['estimated_cost_min']),
                'estimated_cost_max': float(row['estimated_cost_max']),
                'repair_action': row['repair_action']
            }
    
    with open(os.path.join(MODEL_DIR, 'cost_mapping.json'), 'w', encoding='utf-8') as f:
        json.dump(cost_mapping, f, indent=2, ensure_ascii=False)
    
    print(f"Models saved to {MODEL_DIR}")
    print(f"  - vectorizer.pkl")
    print(f"  - diagnosis_model.pkl")
    print(f"  - label_encoders.pkl")
    print(f"  - metadata.json")
    print(f"  - cost_mapping.json")


def main():
    """Main training pipeline."""
    print("=" * 60)
    print("Car Diagnosis Decision Tree Model Training")
    print("=" * 60)
    
    try:
        # Load data
        json_data = load_json_data()
        
        # Convert to DataFrame
        df = convert_to_dataframe(json_data)
        
        # Prepare features
        X, y, vectorizer, label_encoders, y_columns = prepare_features(df)
        
        # Train model
        model, X_test, y_test = train_decision_tree(X, y, y_columns)
        
        # Save models
        save_models(vectorizer, model, label_encoders, y_columns, df)
        
        print("\n" + "=" * 60)
        print("Training completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nError during training: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == '__main__':
    main()

