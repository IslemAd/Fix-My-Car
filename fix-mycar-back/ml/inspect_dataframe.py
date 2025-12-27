"""
Inspect the DataFrame created from JSON dataset
Shows the structure and sample data
"""

import pandas as pd
import json
import os

# Paths
DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'automotive_faults_aktc_obike_et_al.json')


def load_json_data():
    """Load JSON dataset."""
    print("=" * 60)
    print("Loading JSON dataset...")
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"[OK] Loaded {len(data)} records")
    return data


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
    
    if 'Module' in part_involved or 'Control' in part_involved:
        cost += 50
    if 'Compressor' in part_involved or 'Turbo' in part_involved:
        cost += 100
    
    return cost


def estimate_cost_max(category, part_involved):
    """Estimate maximum repair cost."""
    min_cost = estimate_cost_min(category, part_involved)
    return int(min_cost * 2.5)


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


def convert_to_dataframe(data):
    """Convert JSON data to pandas DataFrame."""
    print("\n" + "=" * 60)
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
        
        # Determine severity based on category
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
    print(f"[OK] Created DataFrame with {len(df)} records")
    return df


def display_dataframe_info(df):
    """Display comprehensive DataFrame information."""
    print("\n" + "=" * 60)
    print("DATAFRAME INFORMATION")
    print("=" * 60)
    
    # Basic info
    print(f"\n[INFO] Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    
    # Column names
    print(f"\n[COLUMNS] ({len(df.columns)}):")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i}. {col}")
    
    # Data types
    print(f"\n[DATA TYPES]:")
    print(df.dtypes)
    
    # Missing values
    print(f"\n[MISSING VALUES]:")
    missing = df.isnull().sum()
    if missing.sum() == 0:
        print("   [OK] No missing values!")
    else:
        print(missing[missing > 0])
    
    # Unique values per column
    print(f"\n[UNIQUE VALUES PER COLUMN]:")
    for col in df.columns:
        unique_count = df[col].nunique()
        print(f"   {col}: {unique_count} unique values")
    
    # Category distribution
    print(f"\n[CATEGORY DISTRIBUTION]:")
    print(df['category'].value_counts())
    
    # Severity distribution
    print(f"\n[SEVERITY DISTRIBUTION]:")
    print(df['severity'].value_counts())
    
    # Urgency distribution
    print(f"\n[URGENCY DISTRIBUTION]:")
    print(df['urgency'].value_counts())


def display_sample_data(df, n=5):
    """Display sample rows from DataFrame."""
    print("\n" + "=" * 60)
    print(f"SAMPLE DATA (First {n} rows)")
    print("=" * 60)
    
    # Display first n rows
    print("\n[FIRST FEW ROWS]:")
    print(df.head(n).to_string())
    
    # Display a random sample
    print("\n" + "=" * 60)
    print("RANDOM SAMPLE")
    print("=" * 60)
    sample = df.sample(min(3, len(df)))
    for idx, row in sample.iterrows():
        print(f"\n--- Record {idx} ---")
        print(f"Category: {row['category']}")
        print(f"Subcategory: {row['subcategory']}")
        print(f"Symptoms: {row['symptoms_list']}")
        print(f"Severity: {row['severity']}")
        print(f"Urgency: {row['urgency']}")
        print(f"Cost: {row['estimated_cost_min']}€ - {row['estimated_cost_max']}€")
        print(f"Symptom Text (first 100 chars): {row['symptom'][:100]}...")


def display_statistics(df):
    """Display statistical information."""
    print("\n" + "=" * 60)
    print("STATISTICS")
    print("=" * 60)
    
    # Cost statistics
    print(f"\n[COST STATISTICS]:")
    print(f"   Min Cost Range: {df['estimated_cost_min'].min()}EUR - {df['estimated_cost_max'].min()}EUR")
    print(f"   Max Cost Range: {df['estimated_cost_min'].max()}EUR - {df['estimated_cost_max'].max()}EUR")
    print(f"   Average Min Cost: {df['estimated_cost_min'].mean():.2f}EUR")
    print(f"   Average Max Cost: {df['estimated_cost_max'].mean():.2f}EUR")
    
    # Symptom text length
    df['symptom_length'] = df['symptom'].str.len()
    print(f"\n[SYMPTOM TEXT LENGTH]:")
    print(f"   Min: {df['symptom_length'].min()} characters")
    print(f"   Max: {df['symptom_length'].max()} characters")
    print(f"   Average: {df['symptom_length'].mean():.2f} characters")


def main():
    """Main function to inspect DataFrame."""
    try:
        # Load JSON data
        json_data = load_json_data()
        
        # Convert to DataFrame
        df = convert_to_dataframe(json_data)
        
        # Display information
        display_dataframe_info(df)
        
        # Display sample data
        display_sample_data(df, n=5)
        
        # Display statistics
        display_statistics(df)
        
        # Save to CSV for easy viewing
        csv_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'dataframe_output.csv')
        df.to_csv(csv_path, index=False, encoding='utf-8')
        print(f"\n[SAVED] DataFrame saved to CSV: {csv_path}")
        
        print("\n" + "=" * 60)
        print("[SUCCESS] DataFrame inspection complete!")
        print("=" * 60)
        
        return df
        
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == '__main__':
    df = main()
    
    # Interactive mode - ask if user wants to see more
    if df is not None:
        print("\n" + "=" * 60)
        print("INTERACTIVE MODE")
        print("=" * 60)
        print("\nYou can now use the DataFrame 'df' in Python:")
        print("  - df.head() - See first 5 rows")
        print("  - df.info() - See DataFrame info")
        print("  - df.describe() - See statistics")
        print("  - df['category'].value_counts() - Count categories")

