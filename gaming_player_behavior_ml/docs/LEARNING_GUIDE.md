# Learning Guide

## 1. Problem Statement

Game developers want to know whether a player will continue playing or quit. This project uses player activity data to predict the target value:

```text
churn = 1 -> player may quit
churn = 0 -> player may continue
```

This is a **classification problem** because the output is a category.

## 2. Dataset Meaning

The dataset contains behavior signals:

- More sessions usually means stronger engagement.
- More days since last login usually means higher churn risk.
- Higher level completion usually means the player is progressing well.
- Too many failed levels may mean the player is frustrated.
- Rewards, purchases, and multiplayer activity usually show interest.

## 3. Machine Learning Workflow

```text
Player Data
    -> Data Cleaning
    -> Feature Selection
    -> Model Training
    -> Testing
    -> Prediction Result
```

## 4. Why Logistic Regression Is Useful For Learning

Logistic regression is a beginner-friendly classification algorithm. It predicts a probability between 0 and 1.

Example:

```text
0.82 = 82% chance the player may quit
```

If the probability is 50% or more, the project predicts churn.

## 5. Why Random Forest Is Useful Later

Random Forest is stronger for real-world datasets because it combines many decision trees. The training script automatically uses Random Forest if scikit-learn is installed.

## 6. Accuracy

Accuracy means:

```text
correct predictions / total predictions
```

Example:

```text
180 correct predictions out of 200 = 90% accuracy
```

## 7. Confusion Matrix

| Term | Meaning |
|---|---|
| True Positive | Model correctly predicted the player will quit |
| True Negative | Model correctly predicted the player will continue |
| False Positive | Model wrongly predicted quit |
| False Negative | Model wrongly predicted continue |

False negatives are important in this project because a developer may miss a player who is actually going to quit.

## 8. How To Present This Project

You can explain it like this:

> This project predicts gaming player churn using machine learning. It studies player behavior such as session time, login frequency, level completion, rewards, purchases, and multiplayer activity. The model learns from past player data and predicts whether a new player is likely to continue or quit. This helps game developers improve retention and user experience.

## 9. Next Improvements

- Use real player data
- Add a web form for prediction
- Add charts for feature analysis
- Compare multiple algorithms
- Store predictions in SQLite or MySQL
- Build a dashboard for game developers
