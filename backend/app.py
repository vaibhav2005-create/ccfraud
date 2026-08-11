import os
import pickle
import pandas as pd
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Point Flask to serve the frontend folder statically
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend'))
app = Flask(__name__, static_folder=frontend_dir, static_url_path='')

# Enable CORS for the frontend to communicate with the backend
CORS(app)

# Serve the main index.html file on the root URL
@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

# Serve any other static files (like css, js, images, or result.html)
@app.route('/<path:path>')
def serve_static(path):
    if os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')

# =====================================================================
# MODEL LOADING
# Load the complete Scikit-Learn pipelines (Preprocessing + Model)
# =====================================================================
models = {}
model_names = ['knn', 'lr', 'svm', 'dt']

for name in model_names:
    model_path = os.path.join(os.path.dirname(__file__), f'model_{name}.pkl')
    try:
        with open(model_path, 'rb') as f:
            models[name] = pickle.load(f)
        print(f"Pipeline {name.upper()} loaded successfully.")
    except FileNotFoundError:
        print(f"Warning: model_{name}.pkl not found. Please run train_model.py first.")

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.json
        
        if not data:
            return jsonify({'success': False, 'error': 'No JSON payload provided'}), 400
        
        # 1. INPUT VALIDATION
        # Validate Algorithm
        algorithm = data.get('algorithm', 'knn').lower()
        if algorithm not in models or models[algorithm] is None:
            return jsonify({
                'success': False, 
                'error': f'Model {algorithm.upper()} not loaded or invalid.'
            }), 400
            
        pipeline = models[algorithm]
        
        # Validate required fields
        required_fields = ['amount', 'merchant', 'type', 'location', 'international']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
                
        # Validate amount
        try:
            amount = float(data['amount'])
            if amount < 0:
                raise ValueError("Amount cannot be negative")
        except ValueError:
            return jsonify({'success': False, 'error': 'Amount must be a valid positive number'}), 400
            
        # 2. CREATE DATAFRAME
        # Map frontend JSON keys strictly to exactly what the Pipeline expects based on the dataset
        features = pd.DataFrame([{
            'Transaction_Amount': amount,
            'Merchant_Category': str(data['merchant']),
            'Transaction_Type': str(data['type']),
            'Location': str(data['location']),
            'International_Transaction': str(data['international'])
        }])
        
        # 3. PREDICTION
        # Pass raw human-readable DataFrame directly to the pipeline.
        # The internal ColumnTransformer handles OneHotEncoding and StandardScaler automatically!
        probabilities = pipeline.predict_proba(features)[0]
        
        # probabilities[1] is the probability of class 1 (Fraud)
        # Convert to percentage exactly as requested (e.g., 0.874 -> 87.4)
        fraud_prob = round(float(probabilities[1]) * 100.0, 2)
        
        is_fraud = fraud_prob >= 50.0
        
        # 4. RISK LEVEL
        # 0-30% LOW, 30-70% MEDIUM, 70-90% HIGH, 90-100% CRITICAL
        if fraud_prob <= 30.0:
            risk_level = "LOW"
        elif fraud_prob <= 70.0:
            risk_level = "MEDIUM"
        elif fraud_prob <= 90.0:
            risk_level = "HIGH"
        else:
            risk_level = "CRITICAL"
            
        # Return properly formatted JSON
        return jsonify({
            'success': True,
            'prediction': 'fraud' if is_fraud else 'genuine',
            'fraud_probability': fraud_prob, # raw float (e.g. 0.987)
            'risk_level': risk_level,
            'algorithm_used': algorithm.upper()
        })

    except Exception as e:
        print(f"Error during prediction: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    # Run the server
    app.run(debug=True, port=5000)
