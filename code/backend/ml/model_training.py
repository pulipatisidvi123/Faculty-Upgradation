import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, classification_report

from backend.ml.preprocessing import FEATURE_COLUMNS
from backend.ml.generate_data import generate_synthetic_dataset

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(BASE_DIR, 'model.pkl')
SCALER_FILE = os.path.join(BASE_DIR, 'scaler.pkl')
EVAL_FILE = os.path.join(BASE_DIR, 'evaluation.json')

def train_and_evaluate_models():
    print("[ML Pipeline] Generating labeled benchmark dataset (1,200 samples)...")
    df = generate_synthetic_dataset(num_samples=1200, random_state=42)

    X = df[FEATURE_COLUMNS]
    y = df['development_need']

    # Train / Test split (80% train, 20% test holdout)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # Standard feature scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    candidate_models = {
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
        'Decision Tree': DecisionTreeClassifier(max_depth=8, random_state=42),
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42)
    }

    results = {}
    best_name = None
    best_f1 = -1.0
    best_model = None

    print("\n[ML Pipeline] Evaluating candidate models:")
    for name, model in candidate_models.items():
        # Fit on scaled training data
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)

        acc = float(accuracy_score(y_test, y_pred))
        prec, rec, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')
        
        cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='f1_weighted')

        results[name] = {
            'accuracy': round(acc, 4),
            'precision': round(float(prec), 4),
            'recall': round(float(rec), 4),
            'f1_score': round(float(f1), 4),
            'cv_f1_mean': round(float(np.mean(cv_scores)), 4),
            'cv_f1_std': round(float(np.std(cv_scores)), 4)
        }
        print(f" - {name}: Accuracy={acc:.4f}, Precision={prec:.4f}, Recall={rec:.4f}, F1-Score={f1:.4f}")

        if f1 > best_f1:
            best_f1 = f1
            best_name = name
            best_model = model

    print(f"\n[ML Pipeline] Selected Best Model: {best_name} with weighted F1 = {best_f1:.4f}")

    # Save artifacts
    joblib.dump(best_model, MODEL_FILE)
    joblib.dump(scaler, SCALER_FILE)

    evaluation_report = {
        'selected_model': best_name,
        'feature_columns': FEATURE_COLUMNS,
        'metrics_comparison': results,
        'dataset_info': {
            'total_samples': len(df),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'is_synthetic': True,
            'disclaimer': 'Benchmark synthetic dataset generated using realistic empirical faculty distributions.'
        }
    }

    with open(EVAL_FILE, 'w') as f:
        json.dump(evaluation_report, f, indent=2)

    print(f"[ML Pipeline] Model saved to {MODEL_FILE}")
    print(f"[ML Pipeline] Scaler saved to {SCALER_FILE}")
    print(f"[ML Pipeline] Evaluation report written to {EVAL_FILE}")

    return best_model, scaler, evaluation_report

if __name__ == '__main__':
    train_and_evaluate_models()
