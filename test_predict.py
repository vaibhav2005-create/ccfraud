import pickle
import pandas as pd
import traceback

def test():
    models = ['knn', 'lr', 'svm', 'dt']
    features = pd.DataFrame([{
        'Transaction_Amount': 5000.0,
        'Merchant_Category': 'Grocery',
        'Transaction_Type': 'Online',
        'Location': 'Delhi',
        'International_Transaction': 'No'
    }])
    
    for name in models:
        try:
            with open(f'backend/model_{name}.pkl', 'rb') as f:
                pipeline = pickle.load(f)
                
            prob = pipeline.predict_proba(features)
            print(f"Prediction successful for {name}:", prob)
            
        except Exception as e:
            print(f"Error in {name}:")
            traceback.print_exc()

if __name__ == "__main__":
    test()
