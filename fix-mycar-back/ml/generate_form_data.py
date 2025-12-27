"""
Generate form data from dataset to match frontend
"""
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'automotive_faults_aktc_obike_et_al.json')

with open(DATA_PATH, 'r', encoding='utf-8') as f:
    data = json.load(f)

# Extract all unique symptoms
all_symptoms_set = set()
for item in data:
    for symptom in item.get('symptoms', []):
        all_symptoms_set.add(symptom)
all_symptoms = sorted(all_symptoms_set)

# Create symptom mapping (convert to frontend format)
symptom_mapping = []
for symptom in all_symptoms:
    # Convert to ID format (lowercase, replace spaces with underscores)
    symptom_id = symptom.lower().replace(' ', '_').replace('/', '_').replace('-', '_')
    symptom_mapping.append({
        'id': symptom_id,
        'label': symptom,
        'original': symptom
    })

# Categories mapping
category_mapping = {
    'ABS System': 'brakes',
    'Brake System': 'brakes',
    'Air Conditioning System': 'cooling',
    'Cooling System': 'cooling',
    'Engine Components': 'engine',
    'Engine Compartment': 'engine',
    'Transmission': 'transmission',
    'Drivetrain': 'transmission',
    'Electrical System': 'electrical',
    'Fuel System': 'fuel_system',
    'Steering': 'suspension',
    'Suspension System': 'suspension',
    'Wheels & Tires': 'suspension',
    'Emissions System': 'other',
    'Liquid Systems': 'other'
}

# Extract warning lights from symptoms
warning_light_keywords = ['light', 'warning', 'indicator', 'lamp']
warning_lights = []
regular_symptoms = []

for symptom in all_symptoms:
    if any(keyword in symptom.lower() for keyword in warning_light_keywords):
        warning_id = symptom.lower().replace(' ', '_').replace('/', '_').replace('-', '_')
        warning_lights.append({
            'id': warning_id,
            'label': symptom
        })
    else:
        regular_symptoms.append(symptom)

print("// Auto-generated from dataset")
print(f"// Total symptoms: {len(all_symptoms)}")
print(f"// Total warning lights: {len(warning_lights)}")
print("\n// Symptoms from dataset:")
print("export const symptoms = [")
for symptom in symptom_mapping[:50]:  # Show first 50
    print(f"  {{ id: \"{symptom['id']}\", label: \"{symptom['label']}\" }},")
print("  // ... more symptoms")
print("];")

print("\n// Warning lights from dataset:")
print("export const warningLightOptions = [")
for light in warning_lights[:20]:
    print(f"  {{ id: \"{light['id']}\", label: \"{light['label']}\" }},")
print("];")

# Save to JSON for frontend
output = {
    'symptoms': symptom_mapping,
    'warning_lights': warning_lights,
    'categories': list(category_mapping.keys())
}

output_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'form_data_mapping.json')
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(output, f, indent=2, ensure_ascii=False)

print(f"\n✅ Saved mapping to {output_path}")

