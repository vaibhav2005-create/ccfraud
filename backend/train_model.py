import os
import pickle
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, 
    roc_auc_score, confusion_matrix, ConfusionMatrixDisplay
)

# =====================================================================
# EDUCATIONAL SCRIPT: CREDIT CARD FRAUD DETECTION
# Overhauled ML Pipeline with robust train/test splits, ColumnTransformer,
# and evaluation metrics suitable for fraud detection.
# =====================================================================

def load_dataset(dataset_path):
    print("Loading dataset...")
    if not os.path.exists(dataset_path):
        raise FileNotFoundError(f"Error: {dataset_path} not found.")
    df = pd.read_csv(dataset_path)
    print(f"Loaded {len(df)} transactions.")
    return df

def preprocess_data(df):
    # Features and Target
    features_cols = ['Transaction_Amount', 'Merchant_Category', 'Transaction_Type', 'Location', 'International_Transaction']
    X = df[features_cols].copy()
    y = df['Fraud_Status'].map({'Legitimate': 0, 'Fraud': 1})
    
    # Train-test split FIRST to prevent data leakage (80% train, 20% test)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    
    # Define Column Transformer for preprocessing
    # Numerical: StandardScaler
    # Categorical: OneHotEncoder (handle_unknown='ignore' allows unseen test categories to not break pipeline)
    numeric_features = ['Transaction_Amount']
    categorical_features = ['Merchant_Category', 'Transaction_Type', 'Location', 'International_Transaction']
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ]
    )
    
    return X_train, X_test, y_train, y_test, preprocessor

def get_models():
    # Class imbalance: Use class_weight='balanced' where supported to handle uneven fraud representation
    return {
        'knn': KNeighborsClassifier(n_neighbors=5),
        'lr': LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42),
        'svm': SVC(probability=True, class_weight='balanced', random_state=42),
        'dt': DecisionTreeClassifier(max_depth=5, class_weight='balanced', random_state=42)
    }

def train_and_evaluate_models(X_train, X_test, y_train, y_test, preprocessor, models, eval_dir):
    os.makedirs(eval_dir, exist_ok=True)
    
    results = []
    
    for name, clf in models.items():
        print(f"Training {name.upper()}...")
        
        # Package preprocessor and classifier into a single Pipeline
        pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', clf)
        ])
        
        # Train on training set ONLY
        pipeline.fit(X_train, y_train)
        
        # Evaluate on unseen test set ONLY
        y_pred = pipeline.predict(X_test)
        
        # Probability for ROC-AUC
        y_prob = pipeline.predict_proba(X_test)[:, 1]
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, zero_division=0)
        rec = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        auc = roc_auc_score(y_test, y_prob)
        
        results.append({
            'Model': name.upper(),
            'Accuracy': acc,
            'Precision': prec,
            'Recall': rec,
            'F1': f1,
            'ROC-AUC': auc,
            'pipeline': pipeline # storing to save later
        })
        
        # Generate and save confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['Legitimate', 'Fraud'])
        
        # Plotting
        plt.figure(figsize=(6, 6))
        disp.plot(cmap=plt.cm.Blues, values_format='d')
        plt.title(f'Confusion Matrix: {name.upper()}')
        cm_path = os.path.join(eval_dir, f'{name}_confusion_matrix.png')
        plt.savefig(cm_path)
        plt.close('all')
        
    return results

def print_comparison_table(results, total, leg, fraud, fraud_rate, train_size, test_size):
    print("\n===========================================")
    print("CREDIT CARD FRAUD DETECTION MODEL TRAINING")
    print("===========================================")
    print(f"\nDataset:")
    print(f"Total Transactions: {total}\n")
    print(f"Legitimate: {leg}")
    print(f"Fraud: {fraud}")
    print(f"Fraud Rate: {fraud_rate:.2f}%\n")
    print(f"Train Set: {train_size}")
    print(f"Test Set: {test_size}\n")
    
    print("===========================================")
    print("MODEL PERFORMANCE")
    print("===========================================")
    print(f"{'Model':<22} {'Accuracy':<9} {'Precision':<9} {'Recall':<9} {'F1':<9} {'ROC-AUC':<9}")
    
    for r in results:
        print(f"{r['Model']:<22} {r['Accuracy']:.4f}   {r['Precision']:.4f}    {r['Recall']:.4f}    {r['F1']:.4f}    {r['ROC-AUC']:.4f}")
    
    print("\n===========================================\n")

def save_models(results, model_dir):
    for r in results:
        pipeline = r['pipeline']
        name = r['Model'].lower()
        if name == 'logistic regression':
            name = 'lr'
        elif name == 'decision tree':
            name = 'dt'
            
        model_path = os.path.join(model_dir, f'model_{name}.pkl')
        
        with open(model_path, 'wb') as f:
            pickle.dump(pipeline, f)
            
    print(f"All 4 full pipelines (preprocessing + model) successfully saved to {model_dir}")

def main():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    dataset_path = os.path.join(base_dir, 'dataset', 'transactions.csv')
    model_dir = os.path.join(base_dir, 'backend')
    eval_dir = os.path.join(base_dir, 'results')
    
    try:
        # 1. Load Data
        df = load_dataset(dataset_path)
        
        total = len(df)
        counts = df['Fraud_Status'].value_counts()
        leg = counts.get('Legitimate', 0)
        fraud = counts.get('Fraud', 0)
        fraud_rate = (fraud / total) * 100
        
        # 2. Preprocess & Split
        X_train, X_test, y_train, y_test, preprocessor = preprocess_data(df)
        
        # 3. Get Models
        models = get_models()
        # Rename keys for better output
        models = {
            'KNN': models['knn'],
            'Logistic Regression': models['lr'],
            'SVM': models['svm'],
            'Decision Tree': models['dt']
        }
        
        # 4. Train & Evaluate
        results = train_and_evaluate_models(X_train, X_test, y_train, y_test, preprocessor, models, eval_dir)
        
        # 5. Print Comparison
        print_comparison_table(results, total, leg, fraud, fraud_rate, len(X_train), len(X_test))
        
        # 6. Save Pipelines
        save_models(results, model_dir)

        
    except Exception as e:
        print(f"An error occurred during training: {str(e)}")

if __name__ == "__main__":
    main()
