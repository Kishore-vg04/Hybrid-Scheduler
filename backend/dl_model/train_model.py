"""
Train and save ML model for scheduler prediction with synthetic data generation.
"""
import pandas as pd
import numpy as np
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from joblib import dump
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def generate_training_data(n_samples: int = 1000) -> pd.DataFrame:
    np.random.seed(42)
    data = []

    for _ in range(n_samples):
        avg_burst = np.random.uniform(1, 10)
        cpu_load = np.random.uniform(0, 100)

        if cpu_load < 40:
            algo = "FCFS"
        elif cpu_load < 70:
            if avg_burst < 3:
                algo = "SJF" if np.random.random() < 0.3 else "RR"
            else:
                algo = "RR"
        else:
            if cpu_load > 90 and 4 < avg_burst < 7:
                algo = "HYBRID"
            elif avg_burst < 4:
                algo = "SJF"
            else:
                algo = "PRIORITY"

        data.append({
            "avg_burst": round(avg_burst, 2),
            "cpu_load": round(cpu_load, 2),
            "best_algo": algo
        })

    df = pd.DataFrame(data)

    logger.info(f"Generated {n_samples} training samples")
    logger.info(f"Algorithm distribution:\n{df['best_algo'].value_counts()}")

    return df


def train_and_save_model(
    n_samples: int = 1000,
    model_path: str = "dl_model/model.pkl"
):
    os.makedirs("dl_model", exist_ok=True)

    logger.info("Generating training data...")
    data = generate_training_data(n_samples)

    data.to_csv("dl_model/training_data.csv", index=False)
    logger.info("Training data saved to dl_model/training_data.csv")

    # Features & labels
    X = data[["avg_burst", "cpu_load"]]
    y = data["best_algo"]

    # 🔹 Encode labels
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    # 🔹 Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y_encoded,
        test_size=0.2,
        random_state=42,
        stratify=y_encoded
    )

    logger.info(f"Training set: {len(X_train)} samples")
    logger.info(f"Test set: {len(X_test)} samples")

    # 🔹 Scale features (VERY IMPORTANT for MLP)
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
# ////////
    # Train model
    logger.info("Training MLPClassifier...")
    model = MLPClassifier(
        hidden_layer_sizes=(16, 8),
        max_iter=3000,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.1,
        n_iter_no_change=50,
        learning_rate_init=0.001,
        solver='adam'
    )

    model.fit(X_train, y_train)

    # Evaluation
    train_acc = accuracy_score(y_train, model.predict(X_train))
    test_acc = accuracy_score(y_test, model.predict(X_test))

    logger.info(f"Training accuracy: {train_acc:.3f}")
    logger.info(f"Test accuracy: {test_acc:.3f}")

    y_pred = model.predict(X_test)

    print("\nClassification Report:")
    print(classification_report(
        y_test,
        y_pred,
        target_names=label_encoder.classes_
    ))

    # 🔹 Save everything
    dump(model, model_path)
    dump(scaler, "dl_model/scaler.pkl")
    dump(label_encoder, "dl_model/label_encoder.pkl")

    logger.info("✅ Model, scaler, and label encoder saved in dl_model/")

    return model, test_acc


if __name__ == "__main__":
    train_and_save_model(n_samples=1000)
