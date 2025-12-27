"""
Car Diagnosis Predictor
Uses trained ML model to predict car problems from symptoms
"""

import os
import json
import joblib
import pandas as pd
import sys

# Add ml directory to path for imports
ml_dir = os.path.dirname(__file__)
if ml_dir not in sys.path:
    sys.path.insert(0, ml_dir)

from symptom_mapping import convert_symptom_ids_to_text

MODEL_DIR = os.path.join(os.path.dirname(__file__), 'models')


class CarDiagnosisPredictor:
    """Predicts car problems based on symptoms."""
    
    def __init__(self):
        self.vectorizer = None
        self.model = None
        self.label_encoders = None
        self.metadata = None
        self.cost_mapping = None
        self._load_models()
    
    def _load_models(self):
        """Load trained models and encoders."""
        try:
            self.vectorizer = joblib.load(os.path.join(MODEL_DIR, 'vectorizer.pkl'))
            self.model = joblib.load(os.path.join(MODEL_DIR, 'diagnosis_model.pkl'))
            self.label_encoders = joblib.load(os.path.join(MODEL_DIR, 'label_encoders.pkl'))
            
            with open(os.path.join(MODEL_DIR, 'metadata.json'), 'r') as f:
                self.metadata = json.load(f)
            
            with open(os.path.join(MODEL_DIR, 'cost_mapping.json'), 'r') as f:
                self.cost_mapping = json.load(f)
                
            print("Models loaded successfully!")
        except FileNotFoundError as e:
            print(f"Warning: Models not found. Please train the model first. Error: {e}")
    
    def predict(self, symptom_text: str) -> dict:
        """
        Predict diagnosis from symptom text.

        Args:
            symptom_text: Comma-separated symptoms

        Returns:
            Dictionary with diagnosis results
        """
        if not self.model:
            return {"error": "Model not loaded. Please train the model first."}

        # Vectorize input
        X = self.vectorizer.transform([symptom_text])

        # Get predictions
        predictions = self.model.predict(X)[0]

        # Get prediction probabilities for confidence
        probabilities = []
        for i, estimator in enumerate(self.model.estimators_):
            proba = estimator.predict_proba(X)[0]
            max_proba = max(proba)
            probabilities.append(max_proba)

        avg_confidence = sum(probabilities) / len(probabilities)

        # Decode predictions
        y_columns = self.metadata['y_columns']
        results = {}

        for i, col in enumerate(y_columns):
            le = self.label_encoders[col]
            results[col] = le.inverse_transform([predictions[i]])[0]

        # Get cost estimates
        diagnosis = results['diagnosis']
        cost_info = self.cost_mapping.get(diagnosis, {})

        return {
            "symptom": symptom_text,
            "category": results['category'],
            "diagnosis": diagnosis,
            "part_involved": results['part_involved'],
            "severity": results['severity'],
            "urgency": results['urgency'],
            "repair_action": cost_info.get('repair_action', 'Consultez un mécanicien'),
            "estimated_cost_min": round(cost_info.get('estimated_cost_min', 0), 2),
            "estimated_cost_max": round(cost_info.get('estimated_cost_max', 0), 2),
            "confidence": round(avg_confidence * 100, 2)
        }

    def predict_from_form(self, symptoms: str, warning_lights: str, category: str, description: str) -> dict:
        """
        Predict diagnosis from frontend form data.

        Args:
            symptoms: Comma-separated symptom IDs (e.g., "strange_noise,vibration")
            warning_lights: Comma-separated warning light IDs (e.g., "check_engine,oil")
            category: Problem category (e.g., "engine", "brakes")
            description: User's problem description in natural language

        Returns:
            Dictionary with diagnosis results
        """
        if not self.model:
            return {"error": "Model not loaded. Please train the model first."}

        # Convert symptom IDs to original text (if they are IDs)
        symptom_text = symptoms
        if symptoms:
            # Check if it looks like IDs (contains underscores) or is already text
            if '_' in symptoms and not ' ' in symptoms:
                # Convert IDs to original symptom text
                symptom_text = convert_symptom_ids_to_text(symptoms)
            else:
                symptom_text = symptoms.replace(",", " ")
        
        warning_text = warning_lights
        if warning_lights:
            if '_' in warning_lights and not ' ' in warning_lights:
                warning_text = convert_symptom_ids_to_text(warning_lights)
            else:
                warning_text = warning_lights.replace(",", " ")
        
        # Combine all inputs for better prediction
        # Use description as primary input since it's natural language
        parts = []
        if description:
            parts.append(description)
        if symptom_text:
            parts.append(symptom_text)
        if warning_text:
            parts.append(warning_text)
        if category:
            parts.append(category)
        
        combined_input = " ".join(parts).strip()
        
        if not combined_input:
            return {"error": "No input provided for prediction"}

        # Vectorize input
        X = self.vectorizer.transform([combined_input])

        # Get predictions
        predictions = self.model.predict(X)[0]

        # Get prediction probabilities for confidence
        probabilities = []
        for i, estimator in enumerate(self.model.estimators_):
            proba = estimator.predict_proba(X)[0]
            max_proba = max(proba)
            probabilities.append(max_proba)

        avg_confidence = sum(probabilities) / len(probabilities)

        # Decode predictions
        y_columns = self.metadata['y_columns']
        results = {}

        for i, col in enumerate(y_columns):
            le = self.label_encoders[col]
            results[col] = le.inverse_transform([predictions[i]])[0]

        # Get cost estimates
        diagnosis = results['diagnosis']
        cost_info = self.cost_mapping.get(diagnosis, {})

        # Ensure symptoms_input and warning_lights_input are arrays
        symptoms_array = []
        if symptoms:
            if isinstance(symptoms, list):
                symptoms_array = symptoms
            elif isinstance(symptoms, str):
                # Split by comma or space
                symptoms_array = [s.strip() for s in symptoms.replace(',', ' ').split() if s.strip()]
        
        warning_lights_array = []
        if warning_lights:
            if isinstance(warning_lights, list):
                warning_lights_array = warning_lights
            elif isinstance(warning_lights, str):
                # Split by comma or space
                warning_lights_array = [w.strip() for w in warning_lights.replace(',', ' ').split() if w.strip()]

        return {
            "symptoms_input": symptoms_array,
            "warning_lights_input": warning_lights_array,
            "category": results['category'],
            "diagnosis": diagnosis,
            "part_involved": results['part_involved'],
            "severity": results['severity'],
            "urgency": results['urgency'],
            "repair_action": cost_info.get('repair_action', 'Consultez un mécanicien'),
            "estimated_cost_min": round(cost_info.get('estimated_cost_min', 0), 2),
            "estimated_cost_max": round(cost_info.get('estimated_cost_max', 0), 2),
            "confidence": round(avg_confidence * 100, 2),
            "description": description
        }
    
    def predict_multiple(self, symptoms: list) -> list:
        """Predict diagnoses for multiple symptoms."""
        return [self.predict(symptom) for symptom in symptoms]


# Singleton instance
_predictor = None


def get_predictor() -> CarDiagnosisPredictor:
    """Get or create predictor instance."""
    global _predictor
    if _predictor is None:
        _predictor = CarDiagnosisPredictor()
    return _predictor

