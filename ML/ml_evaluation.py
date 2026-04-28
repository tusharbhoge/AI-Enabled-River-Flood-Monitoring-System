"""
Flood Monitoring — Full ML Evaluation Script
Generates: metrics table + error analysis graphs
Run this ONCE, then paste the printed output to Claude.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings, os
warnings.filterwarnings("ignore")

# ── Try importing XGBoost (optional) ─────────────────────
try:
    from xgboost import XGBRegressor
    USE_XGB = True
except ImportError:
    print("⚠️  XGBoost not installed — skipping. Run: pip install xgboost")
    USE_XGB = False

os.makedirs("paper_results", exist_ok=True)

# ══════════════════════════════════════════════════════════
# 1. LOAD & PREPARE DATA  (same as your original script)
# ══════════════════════════════════════════════════════════
print("\n📂 Loading CSV...")
df = pd.read_csv("data/river_level_FINAL.csv")
df.columns = df.columns.str.strip()
df["Data Time"]  = pd.to_datetime(df["Data Time"], dayfirst=True)
df = df.sort_values("Data Time").reset_index(drop=True)
df["Data Value"] = df["Data Value"].astype(float)

df["hour"]  = df["Data Time"].dt.hour
df["month"] = df["Data Time"].dt.month

levels = df["Data Value"].values
hours  = df["hour"].values
months = df["month"].values

WINDOW_SIZE = 10
X, y = [], []
for i in range(len(levels) - WINDOW_SIZE):
    window     = levels[i : i + WINDOW_SIZE].tolist()
    next_hour  = hours[i + WINDOW_SIZE]
    next_month = months[i + WINDOW_SIZE]
    X.append(window + [next_hour, next_month])
    y.append(levels[i + WINDOW_SIZE])

X = np.array(X)
y = np.array(y)

split   = int(len(X) * 0.8)
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]
print(f"✅ Train: {len(X_train)} samples | Test: {len(X_test)} samples")

# ══════════════════════════════════════════════════════════
# 2. HELPER — compute all metrics
# ══════════════════════════════════════════════════════════
def compute_metrics(y_true, y_pred, name):
    mae  = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2   = r2_score(y_true, y_pred)
    # MAPE — avoid division by zero
    mask = y_true != 0
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    return {"Model": name, "MAE (m)": mae, "RMSE (m)": rmse, "R²": r2, "MAPE (%)": mape}

# ══════════════════════════════════════════════════════════
# 3. TRAIN ALL MODELS
# ══════════════════════════════════════════════════════════
models = {
    "Linear Regression": LinearRegression(),
    "Decision Tree":     DecisionTreeRegressor(random_state=42),
    "Random Forest":     RandomForestRegressor(n_estimators=100, random_state=42),
}
if USE_XGB:
    models["XGBoost"] = XGBRegressor(n_estimators=100, random_state=42, verbosity=0)

results      = []
predictions  = {}   # store predictions for error analysis

print("\n🔧 Training all models...\n")
for name, clf in models.items():
    print(f"  ⏳ Training {name}...")
    clf.fit(X_train, y_train)
    preds = clf.predict(X_test)
    predictions[name] = preds
    metrics = compute_metrics(y_test, preds, name)
    results.append(metrics)
    print(f"     MAE={metrics['MAE (m)']:.4f} m | RMSE={metrics['RMSE (m)']:.4f} m | "
          f"R²={metrics['R²']:.4f} | MAPE={metrics['MAPE (%)']:.2f}%")

# ══════════════════════════════════════════════════════════
# 4. PRINT FINAL TABLE  ← COPY-PASTE THIS INTO CLAUDE
# ══════════════════════════════════════════════════════════
df_results = pd.DataFrame(results).set_index("Model")
df_results = df_results.round({"MAE (m)": 4, "RMSE (m)": 4, "R²": 4, "MAPE (%)": 2})

print("\n" + "="*65)
print("📊  MODEL COMPARISON TABLE  — copy this to Claude")
print("="*65)
print(df_results.to_string())
print("="*65)

# Also save as CSV
df_results.to_csv("paper_results/model_comparison.csv")
print("✅ Saved: paper_results/model_comparison.csv")

# ══════════════════════════════════════════════════════════
# 5. RANDOM FOREST ERROR ANALYSIS (detailed)
# ══════════════════════════════════════════════════════════
rf_preds  = predictions["Random Forest"]
errors    = y_test - rf_preds          # signed error
abs_err   = np.abs(errors)
time_idx  = np.arange(len(y_test))

mean_err  = np.mean(errors)
std_err   = np.std(errors)
max_err   = np.max(abs_err)
p95_err   = np.percentile(abs_err, 95)

print("\n" + "="*65)
print("📉  RANDOM FOREST ERROR ANALYSIS — copy this to Claude")
print("="*65)
print(f"  Mean Error (bias)      : {mean_err:+.4f} m  ({mean_err*100:+.2f} cm)")
print(f"  Std Dev of Error       : {std_err:.4f} m   ({std_err*100:.2f} cm)")
print(f"  Max Absolute Error     : {max_err:.4f} m   ({max_err*100:.2f} cm)")
print(f"  95th Percentile Error  : {p95_err:.4f} m   ({p95_err*100:.2f} cm)")
print("="*65)

# ══════════════════════════════════════════════════════════
# 6. GENERATE GRAPHS
# ══════════════════════════════════════════════════════════
plt.style.use("seaborn-v0_8-whitegrid")
COLORS = {
    "Linear Regression": "#e74c3c",
    "Decision Tree":     "#f39c12",
    "Random Forest":     "#2ecc71",
    "XGBoost":           "#9b59b6",
}

# ── Graph 1: Model Comparison Bar Chart ──────────────────
fig, axes = plt.subplots(1, 3, figsize=(14, 5))
fig.suptitle("Model Comparison — Flood Level Prediction", fontsize=14, fontweight="bold")

model_names = df_results.index.tolist()
bar_colors  = [COLORS.get(m, "#3498db") for m in model_names]

for ax, metric in zip(axes, ["MAE (m)", "RMSE (m)", "R²"]):
    vals = df_results[metric].values
    bars = ax.bar(model_names, vals, color=bar_colors, width=0.5, edgecolor="white")
    ax.set_title(metric, fontsize=12, fontweight="bold")
    ax.set_xticks(range(len(model_names)))
    ax.set_xticklabels(model_names, rotation=20, ha="right", fontsize=9)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(vals)*0.01,
                f"{val:.4f}", ha="center", va="bottom", fontsize=8)

plt.tight_layout()
plt.savefig("paper_results/graph1_model_comparison.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: paper_results/graph1_model_comparison.png")

# ── Graph 2: Error Analysis (4-panel) ────────────────────
fig = plt.figure(figsize=(14, 10))
fig.suptitle("Random Forest — Error Analysis", fontsize=14, fontweight="bold")
gs  = gridspec.GridSpec(2, 2, figure=fig, hspace=0.4, wspace=0.35)

# Panel A — Actual vs Predicted
ax1 = fig.add_subplot(gs[0, 0])
sample = min(200, len(y_test))
ax1.plot(time_idx[:sample], y_test[:sample],   label="Actual",    color="#2c3e50", lw=1.5)
ax1.plot(time_idx[:sample], rf_preds[:sample], label="Predicted", color="#2ecc71", lw=1.5, ls="--")
ax1.set_title("A. Actual vs Predicted (first 200 samples)", fontweight="bold")
ax1.set_xlabel("Sample Index"); ax1.set_ylabel("Water Level (m)")
ax1.legend(fontsize=9)

# Panel B — Absolute Error over Time
ax2 = fig.add_subplot(gs[0, 1])
ax2.plot(time_idx, abs_err, color="#e74c3c", lw=0.8, alpha=0.7)
ax2.axhline(np.mean(abs_err), color="#c0392b", ls="--", lw=1.5, label=f"Mean = {np.mean(abs_err):.4f} m")
ax2.fill_between(time_idx, 0, abs_err, color="#e74c3c", alpha=0.15)
ax2.set_title("B. Absolute Error vs Time", fontweight="bold")
ax2.set_xlabel("Sample Index"); ax2.set_ylabel("|Error| (m)")
ax2.legend(fontsize=9)

# Panel C — Error Histogram
ax3 = fig.add_subplot(gs[1, 0])
ax3.hist(errors * 100, bins=40, color="#3498db", edgecolor="white", alpha=0.8)
ax3.axvline(mean_err * 100, color="#e74c3c", ls="--", lw=2, label=f"Mean = {mean_err*100:+.2f} cm")
ax3.axvline((mean_err + std_err) * 100, color="#f39c12", ls=":", lw=1.5, label=f"±1σ = {std_err*100:.2f} cm")
ax3.axvline((mean_err - std_err) * 100, color="#f39c12", ls=":", lw=1.5)
ax3.set_title("C. Error Distribution Histogram", fontweight="bold")
ax3.set_xlabel("Error (cm)"); ax3.set_ylabel("Frequency")
ax3.legend(fontsize=9)

# Panel D — Scatter: Actual vs Predicted
ax4 = fig.add_subplot(gs[1, 1])
ax4.scatter(y_test, rf_preds, alpha=0.3, s=8, color="#2ecc71")
mn, mx = min(y_test.min(), rf_preds.min()), max(y_test.max(), rf_preds.max())
ax4.plot([mn, mx], [mn, mx], "r--", lw=1.5, label="Perfect Fit")
ax4.set_title("D. Scatter: Actual vs Predicted", fontweight="bold")
ax4.set_xlabel("Actual Level (m)"); ax4.set_ylabel("Predicted Level (m)")
ax4.legend(fontsize=9)

plt.savefig("paper_results/graph2_error_analysis.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: paper_results/graph2_error_analysis.png")

# ── Graph 3: MAPE comparison bar ─────────────────────────
fig, ax = plt.subplots(figsize=(7, 4))
mape_vals = df_results["MAPE (%)"].values
bars = ax.bar(model_names, mape_vals, color=bar_colors, width=0.5, edgecolor="white")
ax.set_title("MAPE Comparison Across Models (%)", fontsize=12, fontweight="bold")
ax.set_ylabel("MAPE (%)")
ax.set_xticks(range(len(model_names)))
ax.set_xticklabels(model_names, rotation=15, ha="right")
for bar, val in zip(bars, mape_vals):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
            f"{val:.2f}%", ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig("paper_results/graph3_mape_comparison.png", dpi=150, bbox_inches="tight")
plt.close()
print("✅ Saved: paper_results/graph3_mape_comparison.png")

print("\n🎉 ALL DONE! Now:")
print("   1. Look inside the  paper_results/  folder for 3 graphs")
print("   2. Copy the two tables printed above (Model Comparison + Error Analysis)")
print("   3. Paste them to Claude → he will write your final report section!")