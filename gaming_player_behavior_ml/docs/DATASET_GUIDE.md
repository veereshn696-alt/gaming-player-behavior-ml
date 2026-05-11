# Core Trained Dataset Guide

## Dataset File

The main dataset for this project is:

```text
data/processed/core_trained_dataset.csv
```

It contains 5,000 player records.

## Target Column

The model predicts:

```text
churn
```

| Value | Meaning |
|---|---|
| `0` | Player is likely to continue |
| `1` | Player is likely to quit |

The readable version is:

```text
retention_label
```

## Player Segments

The dataset contains realistic player groups:

| Segment | Meaning |
|---|---|
| `loyal` | Active, engaged, low churn risk |
| `casual` | Medium activity, mixed behavior |
| `frustrated` | Many failed levels, higher quit risk |
| `inactive` | Long time since last login, high quit risk |
| `paying` | Makes purchases, usually stronger retention |

## Important Columns

| Column | Meaning |
|---|---|
| `avg_session_minutes` | Average time per game session |
| `sessions_per_week` | How often the player plays |
| `days_since_last_login` | Player inactivity |
| `level_completion_rate` | Progress in game levels |
| `rewards_claimed` | Reward engagement |
| `failed_levels` | Frustration/difficulty signal |
| `in_game_purchases` | Number of purchases |
| `purchase_value` | Approximate spending amount |
| `multiplayer_matches` | Social gameplay activity |
| `support_tickets` | Complaints/help requests |
| `ad_views` | Ads watched by the player |
| `total_playtime_hours` | Monthly playtime estimate |
| `win_rate` | Success rate in gameplay |
| `social_score` | Multiplayer/social engagement score |
| `engagement_score` | Combined engagement score |

## Current Dataset Balance

The current generated dataset has:

```text
Continue players: 2535
Churn players: 2465
```

This balance is good for training because the model sees both outcomes clearly.

## Current Model Result

After training on this dataset:

```text
Accuracy: 96.60%
```

The strongest churn indicators are:

- More days since last login
- More failed levels
- Lower win rate
- Fewer sessions per week
- Lower level completion
- Lower engagement score

## Why This Dataset Is Strong For The Synopsis

This dataset directly matches the synopsis because it includes:

- Playtime
- Login frequency
- Level progress
- Rewards
- Difficulty/frustration
- Purchases
- Multiplayer activity
- Churn prediction

It is suitable for a college project demo, model training, report writing, and presentation.
