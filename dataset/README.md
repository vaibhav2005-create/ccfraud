# Credit Card Fraud Detection Dataset

For the purposes of this educational mini-project, the backend `train_model.py` script generates a **synthetic dataset** by default. This synthetic dataset contains features that perfectly match the human-readable inputs on the frontend UI (e.g., Merchant Category, Device Type, Age). 

## Using the Kaggle Dataset

If you want to use the official [Kaggle Credit Card Fraud Detection dataset](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud):

1. Download `creditcard.csv` from Kaggle.
2. Place it in this `dataset/` folder.
3. You will need to modify the UI (`frontend/predict.html`) to accept the 28 PCA features (`V1` to `V28`) instead of the human-readable fields.
4. Modify `backend/train_model.py` and `backend/app.py` to read `creditcard.csv` and process those specific `V` features.

The synthetic data approach is highly recommended for demonstrations as it provides an intuitive and relatable user experience while still utilizing standard Scikit-Learn machine learning practices.
