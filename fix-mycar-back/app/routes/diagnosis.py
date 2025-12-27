from flask import Blueprint, request, jsonify
import sys
import os

# Add parent directory to path for ml module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from ml.predictor import get_predictor

diagnosis_bp = Blueprint('diagnosis', __name__)

# Map frontend problem categories to backend categories (from actual dataset)
PROBLEM_CATEGORY_MAP = {
    'engine': 'Engine Components',  # Maps to Engine Components or Engine Compartment
    'brakes': 'ABS System',  # Maps to ABS System (dataset has ABS System, not Brake System)
    'transmission': 'Transmission',  # Maps to Transmission or Drivetrain
    'electrical': 'Electrical System',
    'suspension': 'Steering',  # Maps to Steering, Suspension System, or Wheels & Tires
    'cooling': 'Cooling System',  # Maps to Cooling System or Air Conditioning System
    'fuel_system': 'Fuel System',
    'other': 'Emissions System'  # Maps to Emissions System, Liquid Systems, or other
}

# Normalize urgency values (handle variations)
def normalize_urgency(urgency):
    """Normalize urgency value to match frontend expectations."""
    urgency_lower = str(urgency).lower()
    if urgency_lower in ['low']:
        return 'low'
    elif urgency_lower in ['medium', 'med']:
        return 'medium'
    elif urgency_lower in ['high']:
        return 'high'
    elif urgency_lower in ['critical', 'crit']:
        return 'critical'
    else:
        return 'medium'  # Default

# Normalize severity values
def normalize_severity(severity):
    """Normalize severity value to match frontend expectations."""
    severity_lower = str(severity).lower()
    if severity_lower in ['minor']:
        return 'minor'
    elif severity_lower in ['moderate', 'mod']:
        return 'moderate'
    elif severity_lower in ['severe', 'sev']:
        return 'severe'
    elif severity_lower in ['critical', 'crit']:
        return 'critical'
    else:
        return 'moderate'  # Default


@diagnosis_bp.route('/predict', methods=['POST'])
def predict_diagnosis():
    """
    Predict car problem from complete diagnostic form.
    Matches the Next.js frontend form structure.

    Request body:
        {
            "brand": "Peugeot",
            "model": "308",
            "year": "2018",
            "carType": "hatchback",
            "fuelType": "diesel",
            "transmission": "manual",
            "mileage": "85000",
            "problemCategory": "engine",
            "problemSeverity": "moderate",
            "problemDuration": "few_days",
            "problemFrequency": "frequent",
            "symptoms": ["strange_noise", "vibration"],
            "warningLights": ["check_engine"],
            "problemDescription": "Le moteur fait un bruit...",
            "recentMaintenance": "Vidange il y a 3 mois",
            "additionalNotes": ""
        }

    Returns:
        Diagnosis prediction with confidence, costs, and repair suggestions
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    # Extract symptoms array from frontend
    symptoms_list = data.get('symptoms', [])
    warning_lights = data.get('warningLights', [])
    problem_category = data.get('problemCategory', '')
    problem_description = data.get('problemDescription', '')

    if not symptoms_list and not problem_description:
        return jsonify({'error': 'Symptoms or problem description required'}), 400

    # Map frontend category to backend category if needed
    mapped_category = PROBLEM_CATEGORY_MAP.get(problem_category, problem_category)

    # Build symptom string for ML model
    # Handle both array and string formats
    if isinstance(symptoms_list, list):
        symptom_text = " ".join(symptoms_list)
    else:
        symptom_text = str(symptoms_list) if symptoms_list else ""
    
    if isinstance(warning_lights, list):
        warning_text = " ".join(warning_lights)
    else:
        warning_text = str(warning_lights) if warning_lights else ""

    # Get prediction from ML model
    predictor = get_predictor()
    result = predictor.predict_from_form(
        symptoms=symptom_text,
        warning_lights=warning_text,
        category=mapped_category,
        description=problem_description
    )

    if 'error' in result:
        return jsonify(result), 500

    # Ensure symptoms_input and warning_lights_input are arrays
    if isinstance(result.get('symptoms_input'), str):
        result['symptoms_input'] = result['symptoms_input'].split(',') if result['symptoms_input'] else []
    elif not isinstance(result.get('symptoms_input'), list):
        result['symptoms_input'] = symptoms_list if symptoms_list else []
    
    if isinstance(result.get('warning_lights_input'), str):
        result['warning_lights_input'] = result['warning_lights_input'].split(',') if result['warning_lights_input'] else []
    elif not isinstance(result.get('warning_lights_input'), list):
        result['warning_lights_input'] = warning_lights if warning_lights else []

    # Normalize severity and urgency values to match frontend expectations
    result['severity'] = normalize_severity(result.get('severity', 'moderate'))
    result['urgency'] = normalize_urgency(result.get('urgency', 'medium'))

    # Ensure confidence is a number
    if 'confidence' not in result or result['confidence'] is None:
        result['confidence'] = 0.0
    result['confidence'] = float(result['confidence'])

    # Ensure cost values are numbers
    result['estimated_cost_min'] = float(result.get('estimated_cost_min', 0))
    result['estimated_cost_max'] = float(result.get('estimated_cost_max', 0))

    # Add vehicle info to response (matching frontend interface exactly)
    result['vehicle'] = {
        'brand': data.get('brand', ''),
        'model': data.get('model', ''),
        'year': data.get('year', ''),
        'mileage': data.get('mileage', ''),
        'fuelType': data.get('fuelType', ''),
        'transmission': data.get('transmission', '')
    }

    # Ensure description is included
    if 'description' not in result:
        result['description'] = problem_description

    return jsonify({
        'success': True,
        'prediction': result
    })


@diagnosis_bp.route('/predict-multiple', methods=['POST'])
def predict_multiple():
    """
    Predict car problems from multiple symptoms.

    Request body:
        {
            "symptoms": ["symptom 1", "symptom 2", ...]
        }
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'No data provided'}), 400

    symptoms = data.get('symptoms')

    if not symptoms or not isinstance(symptoms, list):
        return jsonify({'error': 'Symptoms array is required'}), 400

    predictor = get_predictor()
    results = predictor.predict_multiple(symptoms)

    return jsonify({
        'success': True,
        'predictions': results
    })


@diagnosis_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all available diagnostic categories."""
    predictor = get_predictor()

    if not predictor.metadata:
        return jsonify({'error': 'Model not loaded'}), 500

    # Get raw values from metadata
    raw_severities = predictor.metadata.get('severities', [])
    raw_urgencies = predictor.metadata.get('urgencies', [])
    
    # Normalize severity and urgency values to match frontend expectations
    normalized_severities = [normalize_severity(s) for s in raw_severities]
    normalized_urgencies = [normalize_urgency(u) for u in raw_urgencies]
    
    # Remove duplicates and sort
    normalized_severities = sorted(list(set(normalized_severities)))
    normalized_urgencies = sorted(list(set(normalized_urgencies)))

    return jsonify({
        'categories': predictor.metadata.get('categories', []),
        'severities': normalized_severities,
        'urgencies': normalized_urgencies
    })


@diagnosis_bp.route('/form-data', methods=['GET'])
def get_form_data():
    """
    Get all dynamic form data from the dataset (symptoms, warning lights, categories).
    This endpoint extracts data directly from the JSON dataset.
    """
    try:
        # Load dataset
        from symptom_mapping import DATA_PATH
        import json
        
        with open(DATA_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract all unique symptoms and warning lights
        all_symptoms = set()
        all_warning_lights = set()
        categories = set()
        
        # Common warning light patterns
        warning_indicators = ['light', 'warning', 'indicator', 'lamp', 'light on', 'light stays', 'light flashing']
        
        for item in data:
            # Extract category
            if 'category' in item:
                categories.add(item['category'])
            
            # Extract symptoms and separate warning lights
            for symptom in item.get('symptoms', []):
                symptom_lower = symptom.lower()
                # Check if it's a warning light
                is_warning_light = any(indicator in symptom_lower for indicator in warning_indicators)
                
                if is_warning_light:
                    all_warning_lights.add(symptom)
                else:
                    all_symptoms.add(symptom)
        
        # Convert symptoms to ID format (same as frontend uses)
        symptoms_list = []
        for symptom in sorted(all_symptoms):
            symptom_id = symptom.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace('(', '').replace(')', '').replace(',', '')
            symptoms_list.append({
                'id': symptom_id,
                'label': symptom
            })
        
        # Convert warning lights to ID format
        warning_lights_list = []
        for warning in sorted(all_warning_lights):
            warning_id = warning.lower().replace(' ', '_').replace('/', '_').replace('-', '_').replace('(', '').replace(')', '').replace(',', '')
            warning_lights_list.append({
                'id': warning_id,
                'label': warning
            })
        
        # Get categories from metadata if available
        predictor = get_predictor()
        metadata_categories = []
        if predictor.metadata:
            metadata_categories = predictor.metadata.get('categories', [])
        
        # Combine dataset categories with metadata categories
        all_categories = sorted(list(set(list(categories) + metadata_categories)))
        
        return jsonify({
            'success': True,
            'symptoms': symptoms_list,
            'warningLights': warning_lights_list,
            'categories': all_categories,
            'problemCategories': [
                {'value': 'engine', 'label': 'Moteur'},
                {'value': 'brakes', 'label': 'Freins'},
                {'value': 'transmission', 'label': 'Transmission / Boîte de vitesses'},
                {'value': 'electrical', 'label': 'Électrique / Électronique'},
                {'value': 'suspension', 'label': 'Suspension / Direction'},
                {'value': 'cooling', 'label': 'Refroidissement'},
                {'value': 'fuel_system', 'label': 'Système de carburant'},
                {'value': 'other', 'label': 'Autre'},
            ]
        })
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

