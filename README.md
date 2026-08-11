# Credit Card Fraud Detection System

> **Disclaimer:** This is an educational machine-learning fraud-risk detection system designed for a BCA project. It is **not** a production banking fraud prevention system and should not be used to process real financial transactions.

## 📌 Project Overview
This project is a Full-Stack Machine Learning Web Application designed to predict whether a credit card transaction is **Genuine** or **Fraudulent**. It features a modern decoupled architecture where a sleek HTML/JS frontend communicates with a Python/Flask API backend. The backend uses Scikit-Learn to evaluate transactions using multiple robust machine learning models.

## ✨ Features
- **Modern User Interface:** A clean, responsive design built without any heavy frontend frameworks (HTML5, CSS3, Vanilla JS).
- **Multi-Algorithm Support:** Choose exactly which ML algorithm evaluates your transaction directly from the UI dropdown.
- **Transparent Explainability:** Rule-based fallback logic clearly explains *why* a transaction was flagged as risky.
- **Robust ML Pipeline:** Uses a complete Scikit-Learn Pipeline (`ColumnTransformer` + `Classifier`) to handle preprocessing without manual data leakage.
- **Dynamic Risk Assessment:** Returns a fraud probability score and categorizes risk into LOW, MEDIUM, HIGH, or CRITICAL.

## 🛠️ Technology Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Backend API:** Python, Flask, Flask-CORS
- **Machine Learning:** Scikit-Learn, Pandas, NumPy
- **Evaluation/Plotting:** Matplotlib

## 📊 Dataset Description
The project is trained on a custom dataset (`dataset/transactions.csv`) containing 100 sample transactions.

### Input Features
The models are trained to evaluate the following human-readable features:
- **Amount:** The total value of the transaction.
- **Merchant Category:** The type of store (e.g., Electronics, Grocery, Travel).
- **Transaction Type:** How the payment was made (e.g., Online, POS, ATM).
- **Location:** The city where the transaction occurred.
- **International Transaction:** Whether the transaction occurred outside the home country (Yes/No).

## 🧠 Machine Learning Workflow

### 1. Preprocessing
To avoid data leakage, data is scaled and encoded within a Scikit-Learn `ColumnTransformer`:
- Numerical data (`Transaction_Amount`) is scaled using `StandardScaler`.
- Categorical data is encoded using `OneHotEncoder(handle_unknown='ignore')`.

### 2. Train/Test Split
The data is aggressively split into **80% Training Data** and **20% Testing Data**.
- `random_state=42` ensures reproducible results.
- `stratify=y` ensures the class imbalance ratio is preserved perfectly in both the training and testing sets.

### 3. ML Algorithms Evaluated
We evaluate four distinct classification models:
1. **K-Nearest Neighbors (KNN)**
2. **Logistic Regression (LR)**
3. **Support Vector Machine (SVM)**
4. **Decision Tree (DT)**

Where supported, algorithms are configured with `class_weight='balanced'` to prevent the models from heavily biasing toward legitimate transactions due to class imbalance.

### 4. Evaluation Metrics
Instead of relying solely on Accuracy (which is misleading in fraud detection), we calculate:
- **Precision:** How many transactions predicted as fraud were actually fraud.
- **Recall:** How many actual fraudulent transactions were successfully detected (Critical for banking).
- **F1 Score:** The harmonic balance of precision and recall.
- **ROC-AUC:** The model's ability to distinguish between classes based on probability scores.
- **Confusion Matrices:** Visual matrices are saved to `backend/evaluation/`.

*All metrics are calculated exclusively on the unseen 20% test dataset.*

## 🚀 How to Run the Project

### 1. Setup Environment
Open your terminal and activate your virtual environment:
```powershell
.\.venv\Scripts\Activate
```
Install the required dependencies:
```powershell
pip install -r backend/requirements.txt
```

### 2. Train the Models
Train the pipelines and generate evaluation metrics:
```powershell
python backend/train_model.py
```
*(This will generate four `model_*.pkl` files containing the full pipelines, and output a performance table in your console).*

### 3. Start the Backend Server
Start the Flask API server:
```powershell
python backend/app.py
```

### 4. Open the Frontend
Leave the terminal running. Open your File Explorer, navigate to the `frontend/` folder, and double-click `index.html` to open the UI in your web browser. 

## ⚠️ Limitations
- **Small Dataset:** The models are trained on an extremely small custom dataset (100 rows). Real fraud detection requires millions of rows for robust accuracy.
- **Rule-Based Explanations:** True ML explainability (like SHAP values) is beyond the scope of this project; the UI uses a transparent rule-based engine to explain flags.
