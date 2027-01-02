import sys
import pandas as pd
from backend.database import ROOT
from backend.data import clean

sys.path.append(str(ROOT / "ml"))
from features import add_features

def row(**changes):
    base = {"Date": "2024-01-31", "Store ID": "S001", "Product ID": "P0001",
            "Category": "Electronics", "Region": "North", "Inventory Level": 100,
            "Units Sold": 40, "Units Ordered": 0, "Price": 70, "Discount": 5,
            "Competitor Pricing": 72, "Promotion": 0, "Seasonality": "Winter",
            "Epidemic": 0}
    return {**base, **changes}

def test_upload_cleaning():
    df = pd.DataFrame([row(), row(), row(**{"Product ID": "P0002", "Units Sold": -5})])
    _, report = clean(df)
    assert report == {"received": 3, "duplicates_removed": 1,
                      "invalid_removed": 1, "loaded": 1}

def test_features_do_not_use_today():
    df = pd.DataFrame({
        "sale_date": pd.date_range("2024-01-01", periods=30),
        "store_id": "S001", "product_id": "P0001",
        "units_sold": range(30), "epidemic": 0, "competitor_pricing": 10.0})
    before = add_features(df).iloc[-1]
    df.loc[29, "units_sold"] = 9999
    after = add_features(df).iloc[-1]
    for col in ["lag_1", "lag_7", "lag_28", "avg_7", "avg_28"]:
        assert before[col] == after[col]