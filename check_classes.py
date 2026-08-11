import pickle

with open('backend/model_knn.pkl', 'rb') as f:
    pipeline = pickle.load(f)
    
print("Classes:", pipeline.classes_)
