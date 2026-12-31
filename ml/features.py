from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CATEGORICAL = ["store_id", "product_id", "category", "region",
               "seasonality", "weekday", "month"]
NUMERIC = ["lag_1", "lag_7", "lag_28", "avg_7", "avg_28", "inventory_level",
           "price", "discount", "promotion", "prev_epidemic",
           "prev_competitor_price"]
FEATURES = CATEGORICAL + NUMERIC

def add_features(df):
    keys = ["store_id", "product_id"]
    df = df.sort_values(keys + ["sale_date"]).copy()
    g = df.groupby(keys)
    for lag in [1, 7, 28]:
        df[f"lag_{lag}"] = g["units_sold"].shift(lag)
    for window in [7, 28]:
        df[f"avg_{window}"] = g["units_sold"].transform(
            lambda s: s.shift(1).rolling(window).mean())
    df["prev_epidemic"] = g["epidemic"].shift(1)
    df["prev_competitor_price"] = g["competitor_pricing"].shift(1)
    df["weekday"] = df["sale_date"].dt.dayofweek
    df["month"] = df["sale_date"].dt.month
    return df

def load_features():
    df = pd.read_csv(ROOT / "data" / "processed" / "sales_clean.csv",
                     parse_dates=["sale_date"])
    return add_features(df).dropna()

def split_by_date(df, days=90):
    test_start = df["sale_date"].max() - pd.Timedelta(days=days - 1)
    val_start = test_start - pd.Timedelta(days=days)
    return (df[df["sale_date"] < val_start],
            df[(df["sale_date"] >= val_start) & (df["sale_date"] < test_start)],
            df[df["sale_date"] >= test_start])