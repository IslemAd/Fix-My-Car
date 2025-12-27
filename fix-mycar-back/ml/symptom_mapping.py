"""
Map frontend symptom IDs to original dataset symptom text
"""
import json
import os

DATA_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'automotive_faults_aktc_obike_et_al.json')

def load_symptom_mapping():
    """Load symptom ID to original text mapping."""
    with open(DATA_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Create mapping from symptom ID to original text
    symptom_map = {}
    for item in data:
        for symptom in item.get('symptoms', []):
            # Convert to ID format (same as frontend)
            symptom_id = symptom.lower().replace(' ', '_').replace('/', '_').replace('-', '_')
            symptom_map[symptom_id] = symptom
    
    return symptom_map

# Create global mapping
SYMPTOM_ID_TO_TEXT = load_symptom_mapping()

def convert_symptom_ids_to_text(symptom_ids):
    """
    Convert frontend symptom IDs to original dataset symptom text.
    
    Args:
        symptom_ids: List of symptom IDs or comma-separated string
        
    Returns:
        String with original symptom texts
    """
    if isinstance(symptom_ids, str):
        symptom_ids = [s.strip() for s in symptom_ids.split(',') if s.strip()]
    
    if not symptom_ids:
        return ""
    
    # Convert IDs to original text
    symptom_texts = []
    for symptom_id in symptom_ids:
        original_text = SYMPTOM_ID_TO_TEXT.get(symptom_id, symptom_id.replace('_', ' '))
        symptom_texts.append(original_text)
    
    return " ".join(symptom_texts)

