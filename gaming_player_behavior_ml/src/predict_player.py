import json
import pickle
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
JSON_MODEL_PATH = PROJECT_ROOT / "models" / "player_behavior_model.json"
SKLEARN_MODEL_PATH = PROJECT_ROOT / "models" / "player_behavior_model.pkl"


EXAMPLE_PLAYER = {
    "avg_session_minutes": 18,
    "sessions_per_week": 2,
    "days_since_last_login": 15,
    "level_completion_rate": 0.22,
    "rewards_claimed": 4,
    "failed_levels": 25,
    "in_game_purchases": 0,
    "purchase_value": 0,
    "multiplayer_matches": 1,
    "support_tickets": 3,
    "ad_views": 40,
    "total_playtime_hours": 2.4,
    "win_rate": 0.18,
    "social_score": 0.02,
    "engagement_score": 0.16,
}


def sigmoid(value):
    import math

    value = max(-60, min(60, value))
    return 1 / (1 + math.exp(-value))


def predict_with_json_model(model_data, player):
    features = model_data["features"]
    scaled_values = [
        (float(player[feature]) - model_data["means"][i]) / model_data["stds"][i]
        for i, feature in enumerate(features)
    ]
    probability = sigmoid(
        sum(weight * value for weight, value in zip(model_data["weights"], scaled_values))
        + model_data["bias"]
    )
    return probability


def predict_with_sklearn_model(model_data, player):
    features = model_data["features"]
    row = [[float(player[feature]) for feature in features]]
    model = model_data["model"]
    return float(model.predict_proba(row)[0][1])


def load_model():
    if SKLEARN_MODEL_PATH.exists():
        with SKLEARN_MODEL_PATH.open("rb") as file:
            return pickle.load(file)

    if JSON_MODEL_PATH.exists():
        return json.loads(JSON_MODEL_PATH.read_text(encoding="utf-8"))

    raise FileNotFoundError("Model not found. Run: python src/train_model.py")


def main():
    model_data = load_model()

    if model_data["model_type"] == "sklearn_random_forest":
        churn_probability = predict_with_sklearn_model(model_data, EXAMPLE_PLAYER)
    else:
        churn_probability = predict_with_json_model(model_data, EXAMPLE_PLAYER)

    prediction = "QUIT / CHURN" if churn_probability >= 0.5 else "CONTINUE PLAYING"

    print("Player Behavior Prediction")
    print("=" * 32)
    print(f"Churn probability: {churn_probability:.2%}")
    print(f"Prediction: {prediction}")


if __name__ == "__main__":
    main()
