# Deployment Guide

## Best Simple Option: Render

1. Upload this `gaming_player_behavior_ml` folder to GitHub.
2. Open Render.
3. Choose **New Web Service**.
4. Connect your GitHub repository.
5. Use these settings:

```text
Build Command: pip install -r requirements.txt
Start Command: python src/web_app.py
```

6. Add this environment variable:

```text
HOST=0.0.0.0
```

Render will provide `PORT` automatically.

## Google Login After Deployment

After Render gives you a public website URL, open Google Cloud Console and add that URL to:

```text
Authorized JavaScript origins
```

Example:

```text
https://your-app-name.onrender.com
```

Keep the local origin too:

```text
http://127.0.0.1:8000
```

## Files Needed For Deployment

```text
src/web_app.py
models/player_behavior_model.json
data/processed/core_trained_dataset.csv
requirements.txt
Procfile
render.yaml
```

## Local Production Test

Run:

```powershell
$env:HOST="0.0.0.0"
$env:PORT="8000"
python src\web_app.py
```

Then open:

```text
http://127.0.0.1:8000
```
