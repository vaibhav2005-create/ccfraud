import pickle
import pandas as pd
import numpy as np

df = pd.read_csv('dataset/transactions.csv')
features = df[['Transaction_Amount', 'Merchant_Category', 'Transaction_Type', 'Location', 'International_Transaction']]

with open('backend/model_lr.pkl', 'rb') as f:
    pipeline = pickle.load(f)

probs = pipeline.predict_proba(features)[:, 1]

print("Looking for borderline transactions (20% to 80% fraud probability)...")
for i, prob in enumerate(probs):
    if 0.20 <= prob <= 0.80:
        print(f"\nTransaction index {i} has {prob*100:.2f}% fraud probability:")
        print(features.iloc[i])
