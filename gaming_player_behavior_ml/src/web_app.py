import html
import json
import math
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "player_behavior_model.json"
GOOGLE_CLIENT_ID = "493099688814-be8rdnv2ck4js581ffg7q9qsp3mgkkv8.apps.googleusercontent.com"
BCCI_LOGO_URL = "https://www.kindpng.com/picc/m/3-37878_bcci-logo-indian-cricket-logo-png-transparent-png.png"
INDIA_TEAM_BACKGROUND_URL = "https://commons.wikimedia.org/wiki/Special:FilePath/The_Prime_Minister%2C_Shri_Narendra_Modi_in_a_group_photograph_with_T_20_World_Cup_winning_team_at_7%2C_Lok_Kalyan_Marg%2C_in_New_Delhi_on_July_04%2C_2024.jpg"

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

FEATURE_LABELS = {
    "avg_session_minutes": "Average Session Minutes",
    "sessions_per_week": "Sessions Per Week",
    "days_since_last_login": "Days Since Last Login",
    "level_completion_rate": "Level Completion Rate",
    "rewards_claimed": "Rewards Claimed",
    "failed_levels": "Failed Levels",
    "in_game_purchases": "In-game Purchases",
    "purchase_value": "Purchase Value",
    "multiplayer_matches": "Multiplayer Matches",
    "support_tickets": "Support Tickets",
    "ad_views": "Ad Views",
    "total_playtime_hours": "Total Playtime Hours",
    "win_rate": "Win Rate",
    "social_score": "Social Score",
    "engagement_score": "Engagement Score",
}

DEFAULT_PLAYER = {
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
    value = max(-60, min(60, value))
    return 1 / (1 + math.exp(-value))


def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not found. Run python src/train_model.py first.")
    return json.loads(MODEL_PATH.read_text(encoding="utf-8"))


def predict_churn_probability(model, player):
    scaled_values = [
        (float(player[feature]) - model["means"][i]) / model["stds"][i]
        for i, feature in enumerate(model["features"])
    ]
    score = (
        sum(weight * value for weight, value in zip(model["weights"], scaled_values))
        + model["bias"]
    )
    return sigmoid(score)


def parse_player_from_body(body):
    parsed = parse_qs(body)
    model = load_model()
    player = {}
    for feature in model["features"]:
        raw_value = parsed.get(feature, [DEFAULT_PLAYER[feature]])[0]
        player[feature] = float(raw_value)
    return player


def build_input(feature, value):
    step = "0.01" if feature in {"level_completion_rate", "win_rate", "social_score", "engagement_score", "total_playtime_hours", "purchase_value"} else "1"
    min_value = "0"
    max_value = "1" if feature in {"level_completion_rate", "win_rate", "social_score", "engagement_score"} else ""
    max_attribute = f'max="{max_value}"' if max_value else ""
    label = FEATURE_LABELS[feature]
    safe_value = html.escape(str(value))
    return f"""
      <label>
        <span>{label}</span>
        <input name="{feature}" type="number" min="{min_value}" {max_attribute} step="{step}" value="{safe_value}" required>
      </label>
    """


def build_career_suggestions(player, probability):
    suggestions = []

    if probability >= 0.5:
        suggestions.append(
            "Retention risk is high. Create a short improvement plan with weekly targets and review progress after every match block."
        )
    else:
        suggestions.append(
            "Retention signal is strong. Maintain the current routine and focus on converting consistency into higher performance."
        )

    if player["days_since_last_login"] > 7:
        suggestions.append(
            "Increase practice regularity. A player should return to training frequently, even for short focused sessions."
        )

    if player["failed_levels"] > 20:
        suggestions.append(
            "Work on pressure handling and decision-making. Reduce repeated mistakes by reviewing weak areas after each session."
        )

    if player["win_rate"] < 0.45:
        suggestions.append(
            "Improve match quality through fundamentals: timing, shot selection, bowling discipline, field awareness, and fitness."
        )

    if player["engagement_score"] < 0.45:
        suggestions.append(
            "Build discipline with a fixed routine: warm-up, skill drills, match simulation, recovery, and performance notes."
        )

    if player["social_score"] < 0.35 or player["multiplayer_matches"] < 10:
        suggestions.append(
            "Play more team-based sessions. Communication, leadership, and teamwork are important for a better cricket career."
        )

    if player["support_tickets"] > 3:
        suggestions.append(
            "Identify frustration points early. A coach or mentor should help the player solve repeated problems calmly."
        )

    if len(suggestions) < 5:
        suggestions.append(
            "Track fitness, consistency, and confidence every week. Small improvements repeated daily create career growth."
        )

    return suggestions[:6]


def build_suggestion_cards(player, probability):
    suggestions = build_career_suggestions(player, probability)
    items = "\n".join(f"<li>{html.escape(suggestion)}</li>" for suggestion in suggestions)
    return f"""
      <section class="panel coach-card">
        <p class="eyebrow dark">Coach's Career Advice</p>
        <h2>Improve Player Quality</h2>
        <ul class="suggestion-list">
          {items}
        </ul>
      </section>
    """


def build_decision_explanation(player, probability, model):
    rows = []
    for index, feature in enumerate(model["features"]):
        scaled_value = (float(player[feature]) - model["means"][index]) / model["stds"][index]
        contribution = scaled_value * model["weights"][index]
        direction = "raises OUT risk" if contribution > 0 else "supports NOT OUT"
        rows.append((feature, contribution, direction, player[feature]))

    strongest_rows = sorted(rows, key=lambda row: abs(row[1]), reverse=True)[:6]
    table_rows = "\n".join(
        f"""
        <tr>
          <td>{html.escape(FEATURE_LABELS[feature])}</td>
          <td>{html.escape(str(value))}</td>
          <td>{direction}</td>
          <td>{contribution:+.3f}</td>
        </tr>
        """
        for feature, contribution, direction, value in strongest_rows
    )
    decision_line = (
        "The trained model compared this player with 5,000 historical-style training records. "
        "Positive contribution values push the decision toward OUT/churn. Negative values support NOT OUT/continue."
    )

    return f"""
      <section class="panel explanation-card">
        <p class="eyebrow dark">How The Decision Was Made</p>
        <h2>Trained Data Review</h2>
        <p>{decision_line}</p>
        <div class="training-summary">
          <span><strong>5,000</strong> trained records</span>
          <span><strong>2,535</strong> continue players</span>
          <span><strong>2,465</strong> churn players</span>
          <span><strong>{probability:.2%}</strong> churn probability</span>
        </div>
        <table class="decision-table">
          <thead>
            <tr>
              <th>Factor</th>
              <th>Entered Value</th>
              <th>Model Meaning</th>
              <th>Impact</th>
            </tr>
          </thead>
          <tbody>
            {table_rows}
          </tbody>
        </table>
      </section>
    """


def build_page(player=None, probability=None, model=None):
    player = player or DEFAULT_PLAYER
    prediction = ""
    main_content = ""

    if probability is not None:
        model = model or load_model()
        label = "OUT" if probability >= 0.5 else "NOT OUT"
        decision_text = "Player likely to quit" if probability >= 0.5 else "Player likely to continue"
        result_class = "danger" if probability >= 0.5 else "success"
        confidence = "Umpire's Call" if 0.42 <= probability <= 0.58 else "Clear Evidence"
        prediction = f"""
          <section class="result drs-result {result_class}">
            <div class="drs-topline">
              <span>Decision Review System</span>
              <span>Player Retention Review</span>
            </div>
            <div class="drs-screen">
              <div class="stumps" aria-hidden="true">
                <span></span><span></span><span></span>
              </div>
              <div>
                <p class="eyebrow">Third Umpire Decision</p>
                <h2>{label}</h2>
                <p>{decision_text}</p>
              </div>
            </div>
            <div class="drs-metrics">
              <span>Churn probability <strong>{probability:.2%}</strong></span>
              <span>{confidence}</span>
            </div>
          </section>
        """
        main_content = f"""
          {prediction}
          {build_decision_explanation(player, probability, model)}
          {build_suggestion_cards(player, probability)}
          <div class="result-actions">
            <a class="reset" href="/">Review Another Player</a>
          </div>
        """
    else:
        inputs = "\n".join(build_input(feature, player[feature]) for feature in FEATURES)
        main_content = f"""
          <section class="login-required" id="login-required">
            <h2>Google sign-in optional</h2>
            <p id="login-required-text">You can sign in with Google, or use the prediction demo directly.</p>
          </section>
          <section class="panel">
            <form method="post" action="/predict" id="prediction-form">
              <div class="grid">
                {inputs}
              </div>
              <div class="actions">
                <button type="submit" id="predict-button">Show DRS Result</button>
                <a class="reset" href="/">Reset Values</a>
              </div>
            </form>
          </section>
        """

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>BCCI Cricket Player Prediction</title>
  <script src="https://accounts.google.com/gsi/client" async defer></script>
  <style>
    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      color: #f8fbff;
      background:
        linear-gradient(180deg, rgba(3, 13, 42, 0.78), rgba(3, 13, 42, 0.9)),
        linear-gradient(90deg, transparent 49%, rgba(255, 255, 255, 0.12) 49%, rgba(255, 255, 255, 0.12) 51%, transparent 51%),
        radial-gradient(circle at 50% 16%, rgba(255, 214, 102, 0.28), transparent 18%),
        radial-gradient(ellipse at 50% 105%, rgba(20, 133, 91, 0.72), transparent 38%),
        url("{INDIA_TEAM_BACKGROUND_URL}") center top / cover no-repeat fixed,
        linear-gradient(115deg, rgba(2, 14, 54, 0.84), rgba(5, 32, 93, 0.76)),
        linear-gradient(180deg, #071a52 0%, #082a71 44%, #061334 100%);
      background-attachment: fixed;
      min-height: 100vh;
    }}

    body::before {{
      position: fixed;
      inset: auto 8% 0;
      z-index: -1;
      height: 34vh;
      content: "";
      background:
        repeating-linear-gradient(90deg, rgba(255,255,255,0.08) 0 2px, transparent 2px 84px),
        linear-gradient(180deg, rgba(197, 147, 70, 0.72), rgba(111, 74, 29, 0.72));
      border-radius: 44% 44% 0 0;
      box-shadow: 0 -22px 80px rgba(255, 207, 64, 0.16);
    }}

    header {{
      color: white;
      background:
        linear-gradient(90deg, rgba(7, 20, 68, 0.96), rgba(10, 47, 118, 0.93)),
        radial-gradient(circle at 80% 0%, rgba(255, 207, 64, 0.32), transparent 26%);
      border-bottom: 1px solid rgba(255, 207, 64, 0.38);
      box-shadow: 0 18px 50px rgba(0, 0, 0, 0.26);
    }}

    .topbar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      max-width: 980px;
      margin: 0 auto;
      padding: 18px 24px;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
      font-weight: 800;
      line-height: 1.2;
    }}

    .bcci-logo {{
      width: 58px;
      height: 58px;
      object-fit: contain;
      border-radius: 50%;
      padding: 5px;
      background: rgba(255, 255, 255, 0.96);
      box-shadow: 0 0 0 2px rgba(255, 207, 64, 0.72), 0 12px 28px rgba(0, 0, 0, 0.32);
    }}

    .brand-text {{
      display: grid;
      gap: 2px;
    }}

    .brand-text small {{
      color: #ffdf72;
      font-size: 12px;
      font-weight: 900;
      text-transform: uppercase;
    }}

    .auth-panel {{
      display: flex;
      min-width: 230px;
      align-items: center;
      justify-content: flex-end;
      gap: 12px;
    }}

    .auth-message {{
      color: #d9edf8;
      font-size: 13px;
      font-weight: 700;
      text-align: right;
    }}

    .user-chip {{
      display: none;
      align-items: center;
      gap: 10px;
      border: 1px solid rgba(255, 255, 255, 0.25);
      border-radius: 8px;
      padding: 8px 10px;
      background: rgba(255, 255, 255, 0.1);
    }}

    .user-chip img {{
      width: 32px;
      height: 32px;
      border-radius: 50%;
    }}

    .user-chip strong {{
      display: block;
      max-width: 150px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      font-size: 13px;
    }}

    .sign-out {{
      min-height: 32px;
      border: 0;
      border-radius: 6px;
      padding: 0 10px;
      color: #184e77;
      background: white;
      font-weight: 700;
      cursor: pointer;
    }}

    .login-required {{
      margin-bottom: 18px;
      border: 1px solid rgba(255, 207, 64, 0.62);
      border-left: 6px solid #ffcf40;
      border-radius: 8px;
      padding: 16px 18px;
      background: rgba(255, 248, 234, 0.96);
      color: #352607;
    }}

    .login-required h2 {{
      margin: 0 0 6px;
      color: #352607;
      font-size: 20px;
      line-height: 1.25;
    }}

    .login-required p {{
      margin: 0;
      line-height: 1.5;
    }}

    .hero-intro {{
      padding: 22px 24px 28px;
    }}

    header h1 {{
      max-width: 980px;
      margin: 0 auto 8px;
      font-size: 30px;
      line-height: 1.2;
    }}

    header p {{
      max-width: 980px;
      margin: 0 auto;
      color: #d9edf8;
      line-height: 1.5;
    }}

    main {{
      max-width: 980px;
      margin: 26px auto;
      padding: 0 18px 30px;
    }}

    .panel {{
      background:
        linear-gradient(180deg, rgba(255, 255, 255, 0.97), rgba(243, 248, 255, 0.97));
      border: 1px solid rgba(255, 207, 64, 0.42);
      border-radius: 8px;
      padding: 22px;
      box-shadow: 0 22px 54px rgba(0, 0, 0, 0.24);
      color: #10213f;
    }}

    .coach-card {{
      margin-bottom: 18px;
      border-color: rgba(255, 207, 64, 0.58);
    }}

    .explanation-card {{
      margin-bottom: 18px;
    }}

    .coach-card h2,
    .explanation-card h2 {{
      margin: 0 0 14px;
      color: #071a52;
      font-size: 26px;
      line-height: 1.2;
    }}

    .explanation-card p {{
      margin: 0 0 16px;
      line-height: 1.55;
      font-weight: 700;
    }}

    .training-summary {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 16px;
    }}

    .training-summary span {{
      min-height: 74px;
      border-radius: 8px;
      padding: 12px;
      background: #eef5ff;
      border: 1px solid #c7d8ed;
      font-weight: 800;
    }}

    .training-summary strong {{
      display: block;
      color: #0a3d91;
      font-size: 22px;
      line-height: 1;
      margin-bottom: 6px;
    }}

    .decision-table {{
      width: 100%;
      border-collapse: collapse;
      overflow: hidden;
      border-radius: 8px;
      font-size: 14px;
    }}

    .decision-table th,
    .decision-table td {{
      border: 1px solid #c7d8ed;
      padding: 10px;
      text-align: left;
      vertical-align: top;
    }}

    .decision-table th {{
      color: white;
      background: #071a52;
    }}

    .decision-table td {{
      background: #fbfdff;
      font-weight: 700;
    }}

    .suggestion-list {{
      display: grid;
      gap: 12px;
      margin: 0;
      padding-left: 22px;
    }}

    .suggestion-list li {{
      line-height: 1.55;
      font-weight: 700;
    }}

    .grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 18px;
    }}

    label span {{
      display: block;
      margin-bottom: 7px;
      font-weight: 700;
      font-size: 14px;
    }}

    input {{
      width: 100%;
      min-height: 42px;
      border: 1px solid #9eb3ca;
      border-radius: 6px;
      padding: 9px 11px;
      font-size: 15px;
      background: #ffffff;
    }}

    input:disabled {{
      background: #ffffff;
      color: #10213f;
    }}

    .actions {{
      display: flex;
      gap: 12px;
      align-items: center;
      margin-top: 22px;
    }}

    button, .reset {{
      min-height: 42px;
      border: 0;
      border-radius: 6px;
      padding: 0 18px;
      font-size: 15px;
      font-weight: 700;
      cursor: pointer;
    }}

    button {{
      color: white;
      background: #0a3d91;
    }}

    button:disabled {{
      cursor: not-allowed;
      opacity: 0.58;
    }}

    .reset {{
      display: inline-flex;
      align-items: center;
      color: #071a52;
      background: #ffdf72;
      text-decoration: none;
    }}

    .result {{
      margin-bottom: 18px;
      border-radius: 8px;
      padding: 0;
      overflow: hidden;
      border: 1px solid rgba(255, 207, 64, 0.58);
      background: #04163d;
      color: #f8fbff;
      box-shadow: 0 26px 60px rgba(0, 0, 0, 0.34);
    }}

    .result h2 {{
      margin: 4px 0 6px;
      color: #ffdf72;
      font-size: clamp(42px, 8vw, 82px);
      line-height: 0.95;
      letter-spacing: 0;
    }}

    .result p {{
      margin: 0;
    }}

    .drs-topline {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 12px 16px;
      background: linear-gradient(90deg, #071a52, #0d47a1);
      border-bottom: 1px solid rgba(255, 207, 64, 0.48);
      color: #ffdf72;
      font-size: 12px;
      font-weight: 900;
      text-transform: uppercase;
    }}

    .drs-screen {{
      display: grid;
      grid-template-columns: 120px 1fr;
      gap: 20px;
      align-items: center;
      min-height: 210px;
      padding: 24px;
      background:
        radial-gradient(circle at 22% 30%, rgba(255, 255, 255, 0.18), transparent 12%),
        linear-gradient(135deg, rgba(9, 64, 144, 0.94), rgba(2, 13, 44, 0.98));
    }}

    .stumps {{
      position: relative;
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 8px;
      width: 98px;
      height: 148px;
      align-items: end;
      justify-self: center;
    }}

    .stumps::before {{
      position: absolute;
      top: 10px;
      left: 5px;
      right: 5px;
      height: 8px;
      content: "";
      background: #ffdf72;
      border-radius: 999px;
      box-shadow: 0 18px 0 rgba(255, 223, 114, 0.65);
    }}

    .stumps span {{
      display: block;
      height: 130px;
      border-radius: 999px 999px 4px 4px;
      background: linear-gradient(180deg, #fff8d8, #ffcf40);
      box-shadow: 0 0 28px rgba(255, 207, 64, 0.38);
    }}

    .drs-metrics {{
      display: flex;
      justify-content: space-between;
      gap: 12px;
      padding: 14px 16px;
      background: #020b24;
      border-top: 1px solid rgba(255, 207, 64, 0.28);
      color: #d9edf8;
      font-weight: 800;
    }}

    .drs-metrics strong {{
      color: #ffdf72;
    }}

    .eyebrow {{
      text-transform: uppercase;
      letter-spacing: 0;
      font-size: 12px;
      font-weight: 700;
    }}

    .eyebrow.dark {{
      color: #0a3d91;
    }}

    .result-actions {{
      display: flex;
      margin-top: 18px;
    }}

    .danger {{
      border-color: rgba(255, 140, 26, 0.72);
    }}

    .success {{
      border-color: rgba(31, 157, 102, 0.72);
    }}

    .source-note {{
      max-width: 980px;
      margin: 0 auto;
      padding: 0 18px 22px;
      color: rgba(248, 251, 255, 0.78);
      font-size: 12px;
    }}

    @media (max-width: 720px) {{
      .topbar {{
        align-items: flex-start;
        flex-direction: column;
      }}

      .auth-panel {{
        width: 100%;
        justify-content: flex-start;
      }}

      .auth-message {{
        text-align: left;
      }}

      header h1 {{
        font-size: 24px;
      }}

      .grid {{
        grid-template-columns: 1fr;
      }}

      .actions {{
        flex-direction: column;
        align-items: stretch;
      }}

      .drs-topline,
      .drs-metrics {{
        flex-direction: column;
      }}

      .drs-screen {{
        grid-template-columns: 1fr;
        text-align: center;
      }}

      .training-summary {{
        grid-template-columns: 1fr;
      }}

      .decision-table {{
        display: block;
        overflow-x: auto;
      }}

      button, .reset {{
        justify-content: center;
        width: 100%;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="topbar">
      <div class="brand">
        <img class="bcci-logo" src="{BCCI_LOGO_URL}" alt="BCCI logo">
        <span class="brand-text">
          <small>Indian Cricket Analytics</small>
          <span>BCCI Style Player Prediction</span>
        </span>
      </div>
      <div class="auth-panel">
        <div id="google-signin"></div>
        <div id="auth-message" class="auth-message"></div>
        <div id="user-chip" class="user-chip">
          <img id="user-photo" alt="">
          <strong id="user-name"></strong>
          <button class="sign-out" id="sign-out-button" type="button">Sign out</button>
        </div>
      </div>
    </div>
    <div class="hero-intro">
      <h1>Cricket Player Behavior Prediction</h1>
      <p>Enter player activity values to predict whether the player may continue playing or quit, styled with an Indian cricket dashboard look.</p>
    </div>
  </header>
  <main>
    {main_content}
  </main>
  <p class="source-note">Background photo: PMO group photograph with India's 2024 T20 World Cup winning team, via Wikimedia Commons. BCCI logo image embedded from KindPNG for personal/demo use.</p>
  <script>
    const GOOGLE_CLIENT_ID = "{GOOGLE_CLIENT_ID}";
    const PLACEHOLDER_CLIENT_ID = "PASTE_YOUR_GOOGLE_CLIENT_ID_HERE";
    const signInContainer = document.getElementById("google-signin");
    const authMessage = document.getElementById("auth-message");
    const userChip = document.getElementById("user-chip");
    const userPhoto = document.getElementById("user-photo");
    const userName = document.getElementById("user-name");
    const signOutButton = document.getElementById("sign-out-button");
    const predictionForm = document.getElementById("prediction-form");
    const predictButton = document.getElementById("predict-button");
    const loginRequired = document.getElementById("login-required");
    const loginRequiredText = document.getElementById("login-required-text");

    function decodeJwt(token) {{
      const payload = token.split(".")[1];
      const normalized = payload.replace(/-/g, "+").replace(/_/g, "/");
      const decoded = decodeURIComponent(
        atob(normalized)
          .split("")
          .map((char) => "%" + ("00" + char.charCodeAt(0).toString(16)).slice(-2))
          .join("")
      );
      return JSON.parse(decoded);
    }}

    function showUser(profile) {{
      signInContainer.style.display = "none";
      authMessage.textContent = "";
      userName.textContent = profile.name || profile.email || "Google user";
      userPhoto.src = profile.picture || "";
      userPhoto.style.display = profile.picture ? "block" : "none";
      userChip.style.display = "flex";
      if (loginRequired) loginRequired.style.display = "none";
      if (predictButton) predictButton.disabled = false;
    }}

    function showSignedOut() {{
      userChip.style.display = "none";
      signInContainer.style.display = "block";
      if (loginRequired) loginRequired.style.display = "block";
      if (predictButton) predictButton.disabled = false;
      if (predictionForm) {{
        predictionForm.querySelectorAll("input").forEach((input) => input.disabled = false);
      }}
    }}

    function handleGoogleCredential(response) {{
      const profile = decodeJwt(response.credential);
      localStorage.setItem("googleUserProfile", JSON.stringify(profile));
      showUser(profile);
    }}

    function initGoogleLogin() {{
      const savedProfile = localStorage.getItem("googleUserProfile");

      if (savedProfile) {{
        showUser(JSON.parse(savedProfile));
        return;
      }}

      showSignedOut();

      if (GOOGLE_CLIENT_ID === PLACEHOLDER_CLIENT_ID) {{
        signInContainer.style.display = "none";
        authMessage.textContent = "Google Client ID needed";
        if (loginRequiredText) {{
          loginRequiredText.textContent = "Add your Google Client ID in src/web_app.py to enable sign-in. Prediction demo still works without login.";
        }}
        return;
      }}

      if (!window.google || !google.accounts || !google.accounts.id) {{
        authMessage.textContent = "Google sign in is loading. Check internet connection if it does not appear.";
        return;
      }}

      google.accounts.id.initialize({{
        client_id: GOOGLE_CLIENT_ID,
        callback: handleGoogleCredential,
      }});

      google.accounts.id.renderButton(signInContainer, {{
        theme: "outline",
        size: "large",
        type: "standard",
        shape: "rectangular",
      }});
    }}

    signOutButton.addEventListener("click", () => {{
      localStorage.removeItem("googleUserProfile");
      showSignedOut();
      initGoogleLogin();
    }});

    window.addEventListener("load", initGoogleLogin);
  </script>
</body>
</html>"""


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_html(build_page())

    def do_POST(self):
        if self.path != "/predict":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        player = parse_player_from_body(body)
        model = load_model()
        probability = predict_churn_probability(model, player)
        self.send_html(build_page(player, probability, model))

    def send_html(self, content):
        data = content.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = HTTPServer((host, port), AppHandler)
    print(f"App running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
