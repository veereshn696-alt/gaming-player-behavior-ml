import csv
import random
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_OUTPUT_PATH = PROJECT_ROOT / "data" / "raw" / "player_behavior.csv"
CORE_OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "core_trained_dataset.csv"


SEGMENTS = {
    "loyal": {
        "weight": 0.24,
        "avg_session_minutes": (65, 180),
        "sessions_per_week": (12, 35),
        "days_since_last_login": (0, 3),
        "level_completion_rate": (0.62, 1.0),
        "rewards_claimed": (28, 95),
        "failed_levels": (0, 18),
        "in_game_purchases": (1, 18),
        "multiplayer_matches": (12, 110),
        "support_tickets": (0, 2),
        "ad_views": (0, 40),
    },
    "casual": {
        "weight": 0.24,
        "avg_session_minutes": (18, 75),
        "sessions_per_week": (3, 14),
        "days_since_last_login": (1, 11),
        "level_completion_rate": (0.25, 0.82),
        "rewards_claimed": (5, 45),
        "failed_levels": (3, 35),
        "in_game_purchases": (0, 5),
        "multiplayer_matches": (0, 32),
        "support_tickets": (0, 3),
        "ad_views": (8, 90),
    },
    "frustrated": {
        "weight": 0.2,
        "avg_session_minutes": (8, 45),
        "sessions_per_week": (1, 9),
        "days_since_last_login": (4, 24),
        "level_completion_rate": (0.08, 0.48),
        "rewards_claimed": (0, 24),
        "failed_levels": (24, 90),
        "in_game_purchases": (0, 3),
        "multiplayer_matches": (0, 16),
        "support_tickets": (1, 9),
        "ad_views": (18, 115),
    },
    "inactive": {
        "weight": 0.2,
        "avg_session_minutes": (2, 30),
        "sessions_per_week": (0, 5),
        "days_since_last_login": (15, 60),
        "level_completion_rate": (0.02, 0.45),
        "rewards_claimed": (0, 15),
        "failed_levels": (5, 60),
        "in_game_purchases": (0, 2),
        "multiplayer_matches": (0, 8),
        "support_tickets": (0, 5),
        "ad_views": (0, 55),
    },
    "paying": {
        "weight": 0.12,
        "avg_session_minutes": (45, 150),
        "sessions_per_week": (8, 28),
        "days_since_last_login": (0, 8),
        "level_completion_rate": (0.42, 0.95),
        "rewards_claimed": (18, 85),
        "failed_levels": (2, 34),
        "in_game_purchases": (8, 35),
        "multiplayer_matches": (4, 75),
        "support_tickets": (0, 4),
        "ad_views": (0, 35),
    },
}


def pick_segment():
    segment_names = list(SEGMENTS.keys())
    weights = [SEGMENTS[name]["weight"] for name in segment_names]
    return random.choices(segment_names, weights=weights, k=1)[0]


def random_value(config, key):
    low, high = config[key]
    if isinstance(low, float) or isinstance(high, float):
        return round(random.uniform(low, high), 2)
    return random.randint(low, high)


def clamp(value, low, high):
    return max(low, min(high, value))


def build_player(player_id):
    segment = pick_segment()
    config = SEGMENTS[segment]

    avg_session_minutes = random_value(config, "avg_session_minutes")
    sessions_per_week = random_value(config, "sessions_per_week")
    days_since_last_login = random_value(config, "days_since_last_login")
    level_completion_rate = random_value(config, "level_completion_rate")
    rewards_claimed = random_value(config, "rewards_claimed")
    failed_levels = random_value(config, "failed_levels")
    in_game_purchases = random_value(config, "in_game_purchases")
    multiplayer_matches = random_value(config, "multiplayer_matches")
    support_tickets = random_value(config, "support_tickets")
    ad_views = random_value(config, "ad_views")

    total_playtime_hours = round(avg_session_minutes * sessions_per_week * 4 / 60, 2)
    purchase_value = round(in_game_purchases * random.uniform(35, 320), 2)
    win_rate = round(
        clamp(
            level_completion_rate - failed_levels / 160 + random.uniform(-0.08, 0.08),
            0.02,
            0.98,
        ),
        2,
    )
    social_score = round(clamp(multiplayer_matches / 110 + random.uniform(-0.05, 0.08), 0, 1), 2)
    engagement_score = round(
        clamp(
            sessions_per_week / 35 * 0.32
            + avg_session_minutes / 180 * 0.2
            + level_completion_rate * 0.22
            + rewards_claimed / 95 * 0.14
            + social_score * 0.12,
            0,
            1,
        ),
        2,
    )

    churn_risk = 0.0
    churn_risk += days_since_last_login * 0.07
    churn_risk += failed_levels * 0.03
    churn_risk += support_tickets * 0.09
    churn_risk += ad_views * 0.004
    churn_risk -= sessions_per_week * 0.075
    churn_risk -= avg_session_minutes * 0.009
    churn_risk -= level_completion_rate * 1.55
    churn_risk -= rewards_claimed * 0.014
    churn_risk -= in_game_purchases * 0.095
    churn_risk -= multiplayer_matches * 0.011
    churn_risk -= win_rate * 0.65
    churn_risk -= engagement_score * 1.15
    churn_risk += random.uniform(-0.55, 0.55)

    churn = 1 if churn_risk > -1.55 else 0
    retention_label = "quit" if churn else "continue"

    return {
        "player_id": f"P{player_id:05d}",
        "player_segment": segment,
        "avg_session_minutes": avg_session_minutes,
        "sessions_per_week": sessions_per_week,
        "days_since_last_login": days_since_last_login,
        "level_completion_rate": level_completion_rate,
        "rewards_claimed": rewards_claimed,
        "failed_levels": failed_levels,
        "in_game_purchases": in_game_purchases,
        "purchase_value": purchase_value,
        "multiplayer_matches": multiplayer_matches,
        "support_tickets": support_tickets,
        "ad_views": ad_views,
        "total_playtime_hours": total_playtime_hours,
        "win_rate": win_rate,
        "social_score": social_score,
        "engagement_score": engagement_score,
        "retention_label": retention_label,
        "churn": churn,
    }


def write_dataset(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    random.seed(42)
    rows = [build_player(player_id) for player_id in range(1, 5001)]
    write_dataset(RAW_OUTPUT_PATH, rows)
    write_dataset(CORE_OUTPUT_PATH, rows)

    churn_count = sum(row["churn"] for row in rows)
    continue_count = len(rows) - churn_count

    print(f"Created raw dataset: {RAW_OUTPUT_PATH}")
    print(f"Created core trained dataset: {CORE_OUTPUT_PATH}")
    print(f"Rows: {len(rows)}")
    print(f"Continue players: {continue_count}")
    print(f"Churn players: {churn_count}")


if __name__ == "__main__":
    main()
