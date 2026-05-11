import csv
import json
import math
import pickle
import random
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "core_trained_dataset.csv"
JSON_MODEL_PATH = PROJECT_ROOT / "models" / "player_behavior_model.json"
SKLEARN_MODEL_PATH = PROJECT_ROOT / "models" / "player_behavior_model.pkl"
REPORT_PATH = PROJECT_ROOT / "reports" / "metrics.txt"

FEATURES = [
    "avg_session_minutes",
    "sessions_per_week",
    "days_since_last_login",
    "level_completion_rate",
    "rewards_claimed",
    "failed_levels",
    "in_game_purchases",
    "purchase_value",
    "multiplayer_matches",
    "support_tickets",
    "ad_views",
    "total_playtime_hours",
    "win_rate",
    "social_score",
    "engagement_score",
]


def load_dataset():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "Core dataset not found. Run: python src/generate_dataset.py"
        )

    rows = []
    with DATA_PATH.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            rows.append(row)

    x = [[float(row[feature]) for feature in FEATURES] for row in rows]
    y = [int(row["churn"]) for row in rows]
    return x, y


def train_test_split(x, y, test_ratio=0.2):
    indexes = list(range(len(x)))
    random.seed(7)
    random.shuffle(indexes)
    split_at = int(len(indexes) * (1 - test_ratio))
    train_indexes = indexes[:split_at]
    test_indexes = indexes[split_at:]

    x_train = [x[i] for i in train_indexes]
    y_train = [y[i] for i in train_indexes]
    x_test = [x[i] for i in test_indexes]
    y_test = [y[i] for i in test_indexes]
    return x_train, x_test, y_train, y_test


def standardize_train(x_train):
    means = []
    stds = []

    for column in zip(*x_train):
        mean = sum(column) / len(column)
        variance = sum((value - mean) ** 2 for value in column) / len(column)
        std = math.sqrt(variance) or 1.0
        means.append(mean)
        stds.append(std)

    return standardize_apply(x_train, means, stds), means, stds


def standardize_apply(rows, means, stds):
    return [
        [(value - means[i]) / stds[i] for i, value in enumerate(row)]
        for row in rows
    ]


def sigmoid(value):
    value = max(-60, min(60, value))
    return 1 / (1 + math.exp(-value))


def train_logistic_regression(x_train, y_train, epochs=900, learning_rate=0.08):
    weights = [0.0 for _ in FEATURES]
    bias = 0.0

    for _ in range(epochs):
        weight_gradients = [0.0 for _ in FEATURES]
        bias_gradient = 0.0

        for row, actual in zip(x_train, y_train):
            prediction = sigmoid(sum(w * v for w, v in zip(weights, row)) + bias)
            error = prediction - actual

            for i, value in enumerate(row):
                weight_gradients[i] += error * value
            bias_gradient += error

        sample_count = len(x_train)
        weights = [
            weight - learning_rate * gradient / sample_count
            for weight, gradient in zip(weights, weight_gradients)
        ]
        bias -= learning_rate * bias_gradient / sample_count

    return weights, bias


def predict_probability(row, weights, bias):
    return sigmoid(sum(w * v for w, v in zip(weights, row)) + bias)


def evaluate_probabilities(probabilities, y_test):
    predictions = [1 if probability >= 0.5 else 0 for probability in probabilities]
    correct = sum(1 for predicted, actual in zip(predictions, y_test) if predicted == actual)
    accuracy = correct / len(y_test)

    true_positive = sum(1 for p, a in zip(predictions, y_test) if p == 1 and a == 1)
    true_negative = sum(1 for p, a in zip(predictions, y_test) if p == 0 and a == 0)
    false_positive = sum(1 for p, a in zip(predictions, y_test) if p == 1 and a == 0)
    false_negative = sum(1 for p, a in zip(predictions, y_test) if p == 0 and a == 1)

    return {
        "accuracy": accuracy,
        "true_positive": true_positive,
        "true_negative": true_negative,
        "false_positive": false_positive,
        "false_negative": false_negative,
    }


def write_report(metrics, model_name, feature_importance, y):
    churn_count = sum(y)
    continue_count = len(y) - churn_count
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "Gaming Player Behavior Prediction - Model Report",
        "=" * 55,
        f"Model used: {model_name}",
        f"Accuracy: {metrics['accuracy']:.2%}",
        f"Dataset rows: {len(y)}",
        f"Continue players: {continue_count}",
        f"Churn players: {churn_count}",
        "",
        "Confusion Matrix",
        f"True Positive  (quit predicted as quit): {metrics['true_positive']}",
        f"True Negative  (continue predicted as continue): {metrics['true_negative']}",
        f"False Positive (continue predicted as quit): {metrics['false_positive']}",
        f"False Negative (quit predicted as continue): {metrics['false_negative']}",
        "",
        "Feature Influence",
    ]

    for feature, score in feature_importance:
        lines.append(f"- {feature}: {score:.4f}")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")


def train_with_sklearn(x, y):
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score, confusion_matrix
    from sklearn.model_selection import train_test_split as sklearn_split

    x_train, x_test, y_train, y_test = sklearn_split(
        x, y, test_size=0.2, random_state=7, stratify=y
    )
    model = RandomForestClassifier(n_estimators=120, random_state=7)
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    tn, fp, fn, tp = confusion_matrix(y_test, predictions).ravel()
    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "true_positive": int(tp),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
    }

    SKLEARN_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    with SKLEARN_MODEL_PATH.open("wb") as file:
        pickle.dump({"model_type": "sklearn_random_forest", "features": FEATURES, "model": model}, file)

    feature_importance = sorted(
        zip(FEATURES, model.feature_importances_),
        key=lambda item: abs(item[1]),
        reverse=True,
    )
    write_report(metrics, "Scikit-learn Random Forest", feature_importance, y)
    return metrics, SKLEARN_MODEL_PATH


def train_with_builtin_model(x, y):
    x_train, x_test, y_train, y_test = train_test_split(x, y)
    x_train_scaled, means, stds = standardize_train(x_train)
    x_test_scaled = standardize_apply(x_test, means, stds)

    weights, bias = train_logistic_regression(x_train_scaled, y_train)
    probabilities = [predict_probability(row, weights, bias) for row in x_test_scaled]
    metrics = evaluate_probabilities(probabilities, y_test)

    JSON_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_MODEL_PATH.write_text(
        json.dumps(
            {
                "model_type": "builtin_logistic_regression",
                "features": FEATURES,
                "means": means,
                "stds": stds,
                "weights": weights,
                "bias": bias,
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    feature_importance = sorted(
        zip(FEATURES, weights),
        key=lambda item: abs(item[1]),
        reverse=True,
    )
    write_report(metrics, "Built-in Logistic Regression", feature_importance, y)
    return metrics, JSON_MODEL_PATH


def main():
    x, y = load_dataset()

    try:
        metrics, model_path = train_with_sklearn(x, y)
    except ImportError:
        metrics, model_path = train_with_builtin_model(x, y)

    print(f"Model saved: {model_path}")
    print(f"Report saved: {REPORT_PATH}")
    print(f"Accuracy: {metrics['accuracy']:.2%}")


if __name__ == "__main__":
    main()
