from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data" / "processed" / "sales_clean.csv",
                 parse_dates=["sale_date"])
keys = ["store_id", "product_id"]
df = df.sort_values(keys + ["sale_date"])
g = df.groupby(keys)

# Features: shift() ensures only earlier days are used
for lag in [1, 7, 28]:
    df[f"lag_{lag}"] = g["units_sold"].shift(lag)
for window in [7, 28]:
    df[f"avg_{window}"] = g["units_sold"].transform(
        lambda s: s.shift(1).rolling(window).mean())
df["prev_epidemic"] = g["epidemic"].shift(1)
df["prev_competitor_price"] = g["competitor_pricing"].shift(1)
df["weekday"] = df["sale_date"].dt.dayofweek
df["month"] = df["sale_date"].dt.month
df = df.dropna()

categorical = ["store_id", "product_id", "category", "region",
               "seasonality", "weekday", "month"]
numeric = ["lag_1", "lag_7", "lag_28", "avg_7", "avg_28", "inventory_level",
           "price", "discount", "promotion", "prev_epidemic",
           "prev_competitor_price"]
features = categorical + numeric

# Split by date: train | 90 days validation | 90 days test
last = df["sale_date"].max()
test_start = last - pd.Timedelta(days=89)
val_start = test_start - pd.Timedelta(days=90)
train = df[df["sale_date"] < val_start]
val = df[(df["sale_date"] >= val_start) & (df["sale_date"] < test_start)]
test = df[df["sale_date"] >= test_start]

def evaluate(name, actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    print(f"{name:20} MAE={mae:.2f} "
          f"RMSE={root_mean_squared_error(actual, predicted):.2f} "
          f"R2={r2_score(actual, predicted):.3f}")
    return mae

def build(model):
    encoder = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), categorical)],
        remainder="passthrough")
    return make_pipeline(encoder, model)

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(
        n_estimators=200, min_samples_leaf=10, max_features=0.5,
        random_state=42, n_jobs=-1),
}

print("VALIDATION")
evaluate("Baseline: last week", val["units_sold"], val["lag_7"])
evaluate("Baseline: 28d avg", val["units_sold"], val["avg_28"])
scores = {}
for name, model in models.items():
    pipe = build(model).fit(train[features], train["units_sold"])
    scores[name] = evaluate(name, val["units_sold"],
                            pipe.predict(val[features]).clip(0))

# Pick on validation, retrain on all earlier data, then test once
best = min(scores, key=scores.get)
history = pd.concat([train, val])
final = build(models[best]).fit(history[features], history["units_sold"])

print("\nTEST, best model:", best)
evaluate("Baseline: 28d avg", test["units_sold"], test["avg_28"])
evaluate(best, test["units_sold"], final.predict(test[features]).clip(0))

(ROOT / "ml" / "models").mkdir(exist_ok=True)
joblib.dump(final, ROOT / "ml" / "models" / "sales_model.joblib", compress=3)