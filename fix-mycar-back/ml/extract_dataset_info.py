"""
Extract categories and symptoms from the dataset to match with frontend
"""
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'automotive_faults_aktc_obike_et_al.json')

with open(DATA_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Extract unique categories
categories = sorted(set([item['category'] for item in data]))
print("Categories in dataset:")
for cat in categories:
    print(f"  - {cat}")

# Extract all unique symptoms
all_symptoms = set()
for item in data:
    for symptom in item.get('symptoms', []):
        all_symptoms.add(symptom)

print(f"\nTotal unique symptoms: {len(all_symptoms)}")
print("\nSample symptoms:")
for i, symptom in enumerate(sorted(all_symptoms)[:20]):
    print(f"  {i+1}. {symptom}")

# Extract subcategories
subcategories = sorted(set([item['subcategory'] for item in data]))
print(f"\nTotal subcategories: {len(subcategories)}")
print("\nSample subcategories:")
for i, subcat in enumerate(subcategories[:20]):
    print(f"  {i+1}. {subcat}")

