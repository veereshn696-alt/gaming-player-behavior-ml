# Gaming Player Behavior Prediction Model

This project follows the synopsis exactly: it studies player activity data and predicts whether a gaming player is likely to **continue playing** or **quit/churn**.

## What You Will Learn

1. How player behavior becomes data
2. How to clean and prepare a dataset
3. How features such as playtime, sessions, rewards, and purchases affect retention
4. How a machine-learning model learns patterns
5. How to test model accuracy
6. How to predict the behavior of a new player

## Project Modules

| Module | File | Purpose |
|---|---|---|
| Data Collection | `src/generate_dataset.py` | Creates a sample gaming dataset |
| Data Preprocessing | `src/train_model.py` | Cleans and scales player features |
| Feature Analysis | `src/train_model.py` | Finds which features affect churn |
| Prediction | `src/predict_player.py` | Predicts continue/quit for one player |
| Result | `reports/metrics.txt` | Shows accuracy and insights |

## Folder Structure

```text
gaming_player_behavior_ml/
  data/
    raw/
    processed/
  models/
  reports/
  src/
    generate_dataset.py
    train_model.py
    predict_player.py
  requirements.txt
```

## Step 1: Create The Dataset

```powershell
python src/generate_dataset.py
```

This creates:

```text
data/raw/player_behavior.csv
data/processed/core_trained_dataset.csv
```

Each row represents one player. The target column is:

```text
churn
```

`churn = 1` means the player may quit.  
`churn = 0` means the player may continue.

The main model uses:

```text
data/processed/core_trained_dataset.csv
```

For column details, read:

```text
docs/DATASET_GUIDE.md
```

## Step 2: Train The Model

```powershell
python src/train_model.py
```

This creates:

```text
models/player_behavior_model.json
reports/metrics.txt
```

If scikit-learn is installed, the script uses it. If not, it uses a small built-in logistic regression model so you can still learn and run the full project.

## Step 3: Predict A New Player

```powershell
python src/predict_player.py
```

The prediction script uses an example player. You can edit the values in `src/predict_player.py` to test different player behaviors.

## Step 4: Open The Browser App

```powershell
python src/web_app.py
```

Then open:

```text
http://127.0.0.1:8000
```

Use the form to enter player activity values and click **Predict Behavior**.

## Optional: Enable Google Login

The browser app has a Google sign-in area, but Google requires your own OAuth Client ID.

1. Go to Google Cloud Console.
2. Create or open a project.
3. Open **APIs & Services**.
4. Open **OAuth consent screen** and complete the basic setup.
5. Open **Credentials**.
6. Create **OAuth client ID**.
7. Choose **Web application**.
8. Add this authorized JavaScript origin:

```text
http://127.0.0.1:8000
```

9. Copy the Client ID.
10. Open `src/web_app.py`.
11. Replace:

```python
GOOGLE_CLIENT_ID = "PASTE_YOUR_GOOGLE_CLIENT_ID_HERE"
```

with your real Client ID.

After that, restart:

```powershell
python src/web_app.py
```

This login is suitable for a local project/demo. For a production website, the Google login token should also be verified on the server.

## Deploy The Project

Read:

```text
DEPLOYMENT.md
```

The project includes `Procfile` and `render.yaml` for Python web deployment.

## Important Features

| Feature | Meaning |
|---|---|
| `avg_session_minutes` | Average time spent per session |
| `sessions_per_week` | How often the player logs in |
| `days_since_last_login` | Inactivity level |
| `level_completion_rate` | Progress through game levels |
| `rewards_claimed` | Engagement with rewards |
| `failed_levels` | Difficulty/frustration indicator |
| `in_game_purchases` | Purchase activity |
| `multiplayer_matches` | Social/multiplayer activity |

## How To Improve Accuracy Later

- Replace the sample dataset with real gaming data
- Add more player behavior features
- Try models such as Decision Tree, Random Forest, or XGBoost
- Tune model settings
- Create a web interface for prediction
- Add real-time tracking in a future version
