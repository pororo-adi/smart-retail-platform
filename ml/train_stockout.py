import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, classification_report,
                             confusion_matrix, precision_recall_curve)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from features import (ROOT, CATEGORICAL, NUMERIC, FEATURES,
                      load_features, split_by_date)

df = load_features()
df["stockout"] = (df["units_sold"] >= df["inventory_level"]).astype(int)
train, val, test = split_by_date(df)

def build(model):
    prep = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", StandardScaler(), NUMERIC)])
    return make_pipeline(prep, model)

models = {
    "Logistic Regression": LogisticRegression(
        class_weight="balanced", max_iter=2000),
    "Random Forest": RandomForestClassifier(
        n_estimators=200, min_samples_leaf=10, class_weight="balanced",
        random_state=42, n_jobs=-1),
}

# PR-AUC: how well the model ranks real stockouts above other rows
print("Stockout rate (validation):", round(val["stockout"].mean(), 3))
print("Baseline PR-AUC:", round(average_precision_score(
    val["stockout"], val["avg_28"] - val["inventory_level"]), 3))
scores = {}
for name, model in models.items():
    pipe = build(model).fit(train[FEATURES], train["stockout"])
    prob = pipe.predict_proba(val[FEATURES])[:, 1]
    scores[name] = (average_precision_score(val["stockout"], prob), prob)
    print(name, "PR-AUC:", round(scores[name][0], 3))

# Choose model and threshold using validation only
best = max(scores, key=lambda n: scores[n][0])
precision, recall, thresholds = precision_recall_curve(
    val["stockout"], scores[best][1])
f1 = 2 * precision * recall / (precision + recall + 1e-9)
threshold = thresholds[f1[:-1].argmax()]

history = pd.concat([train, val])
final = build(models[best]).fit(history[FEATURES], history["stockout"])
prob = final.predict_proba(test[FEATURES])[:, 1]

print("\nTEST, best model:", best, "| threshold:", round(float(threshold), 3))
print("PR-AUC:", round(average_precision_score(test["stockout"], prob), 3))
print(confusion_matrix(test["stockout"], prob >= threshold))
print(classification_report(test["stockout"], prob >= threshold))
print("Baseline rule (stock <= 28-day average):")
print(classification_report(test["stockout"],
                            test["inventory_level"] <= test["avg_28"]))

(ROOT / "ml" / "models").mkdir(exist_ok=True)
joblib.dump({"model": final, "threshold": float(threshold)},
            ROOT / "ml" / "models" / "stockout_model.joblib", compress=3)